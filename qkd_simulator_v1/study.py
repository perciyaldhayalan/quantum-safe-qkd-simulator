"""Reproducible Aer experiments and CSV-based analysis."""

import argparse
from pathlib import Path

import pandas as pd
from scipy.stats import t

from qkd_pipeline import PipelineConfig, run_pipeline
from run_experiments import SCENARIOS


def design(n):
    for name, (eve, depol, flip) in SCENARIOS.items():
        yield "comparison", name, n, depol, flip, 0.0, float(eve), 0.2
    for p in (0.0, 0.05, 0.1, 0.2):
        yield "bit", p, n, 0.0, p, 0.0, 0.0, 0.2
        yield "depol", p, n, p, 0.0, 0.0, 0.0, 0.2
        yield "phase", p, n, 0.0, 0.0, p, 0.0, 0.2
    for p in (0.0, 0.25, 0.5, 0.75, 1.0):
        yield "interception", p, n, 0.0, 0.0, 0.0, p, 0.2
    for size in (n // 4, n // 2, n):
        yield "size", size, size, 0.02, 0.01, 0.0, 0.0, 0.2
    for fraction in (0.1, 0.2, 0.3, 0.4, 0.5):
        yield "sampling", fraction, n, 0.0, 0.0, 0.0, 0.0, fraction


def records(n, runs, seed):
    for index, (study, setting, size, d, f, z, e, fraction) in enumerate(design(n)):
        for run in range(runs):
            config = PipelineConfig(
                n_qubits=size,
                seed=seed + 64 * (index * runs + run),
                grouped=True,
                depol_prob=d,
                flip_prob=f,
                phase_prob=z,
                eve_enabled=bool(e),
                interception_prob=e,
                sample_fraction=fraction,
                pa_output_length=None,
            )
            r = run_pipeline(config)
            pe = r["parameter_estimation"] or {}
            counts = r["counts"]
            row = dict(
                experiment=f"{seed}-{n}-{runs}-{index}-{run}",
                study=study,
                scenario=setting if study == "comparison" else study,
                setting=setting,
                run=run + 1,
                **r["config"],
                **counts,
                status=r["status"],
                sifted=counts["sifted_z"] + counts["sifted_x"],
                budget=(r["educational_key_budget"] or {}).get("estimated_budget_bits"),
                remaining=pe.get("z_remaining_bits"),
                upper=pe.get("z_error_upper_percent"),
                proxy=pe.get("phase_error_proxy_upper_percent"),
                sample_size=pe.get("z_sample_size"),
                sample_errors=pe.get("z_sample_errors"),
                sample=pe.get("z_sample_qber_percent"),
            )
            for basis, flip in (("z", f), ("x", z)):
                q = d / 2 + (1 - d) * flip
                row[basis + "_expected"] = 100 * (e / 4 + (1 - e / 2) * q)
                total = counts["sifted_" + basis]
                row[basis] = 100 * counts[basis + "_errors"] / total if total else None
            yield row


def summarize(raw):
    rows = []
    for (study, setting), group in raw.groupby(["study", "setting"], sort=False):
        for metric in ("z", "x", "sample", "remaining", "upper", "proxy", "budget"):
            values = group[metric].dropna()
            n = len(values)
            se = values.sem()
            mean = values.mean()
            expected = (
                group[metric + "_expected"].iloc[0] if metric in ("z", "x") else None
            )
            margin = t.ppf(0.975, n - 1) * se if n >= 10 and se > 0 else float("nan")
            rows.append(
                dict(
                    study=study,
                    setting=setting,
                    metric=metric,
                    n=n,
                    mean=mean,
                    population_sd=values.std(ddof=0),
                    sample_sd=values.std(),
                    se=se,
                    ci_low=mean - margin,
                    ci_high=mean + margin,
                    expected=expected,
                    deviation=mean - expected if expected is not None else None,
                )
            )
    return pd.DataFrame(rows)


def render(folder):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    raw = pd.read_csv(folder / "raw.csv")
    summary = summarize(raw)
    summary.to_csv(folder / "summary.csv", index=False)
    report = [
        "# Aer study",
        f"{len(raw)} records, {raw.transmitted.sum()} simulated transmissions.",
        "Means across runs. Errors and deviations in percentage points. See summary.csv for dispersion.",
        "",
        "|Scenario|Basis|Mean %|Expected %|Deviation|SE|",
        "|---|---|---:|---:|---:|---:|",
    ]
    for r in summary.query("study=='comparison' and metric in ['z','x']").itertuples():
        report.append(
            f"|{r.setting}|{r.metric.upper()}|{r.mean:.3f}|{r.expected:.3f}|{r.deviation:+.3f}|{r.se:.3f}|"
        )
    for study, label in dict(
        comparison="Channel",
        bit="Bit flip probability",
        phase="Phase flip probability",
        depol="Depolarizing probability",
        interception="Interception probability",
        size="Transmitted qubits",
        sampling="Z test fraction",
        estimation="Transmitted qubits",
    ).items():
        data = summary[summary.study == ("size" if study == "estimation" else study)]
        metrics = {"sampling": ["remaining"], "estimation": ["upper", "proxy"]}.get(
            study, ["z", "x"]
        )
        fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
        for j, metric in enumerate(metrics):
            sub = data[data.metric == metric]
            x = (
                list(range(len(sub)))
                if study == "comparison"
                else sub.setting.astype(float)
            )
            color = ["#096786", "#bc4823"][j]
            title = {
                "remaining": "Remaining Z",
                "upper": "Z upper estimate",
                "proxy": "X phase proxy",
            }.get(metric, metric.upper())
            ax.errorbar(
                x,
                sub["mean"],
                yerr=sub.se.fillna(0),
                color=color,
                capsize=4,
                fmt="os"[j] + ("" if study == "comparison" else "-"),
                label=title,
            )
            if sub.expected.notna().any():
                ax.plot(
                    x,
                    sub.expected,
                    "_" if study == "comparison" else "--",
                    color=color,
                    markersize=20,
                    alpha=0.7,
                    label=title + " theory",
                )
        if study == "comparison":
            ax.set_xticks(x, [str(v).replace("_", " ") for v in sub.setting])
        ax.set(
            xlabel=label,
            ylabel="Candidate bits"
            if study == "sampling"
            else "Error estimate (%)"
            if study == "estimation"
            else "Sifted QBER (%)",
            title="Run means with +/- one standard error",
        )
        ax.grid(axis="y", alpha=0.2)
        ax.legend(ncol=2)
        fig.savefig(folder / (study + ".png"), dpi=150)
        plt.close(fig)
        report.extend(["", f"![{label}]({study}.png)"])
    (folder / "report.md").write_text("\n".join(report) + "\n", encoding="utf8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--research", action="store_true")
    parser.add_argument("--render-only", action="store_true")
    parser.add_argument("--seed", type=int, default=20261229)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    folder = args.output or Path("results") / ("repeat" if args.research else "smoke")
    raw = folder / "raw.csv"
    if args.render_only and not raw.is_file():
        parser.error(f"Missing {raw}. Run the study first or specify --output.")
    if not args.render_only and raw.exists():
        parser.error(f"{raw} already exists. Choose a fresh --output or use --render-only.")
    folder.mkdir(parents=True, exist_ok=True)
    if not args.render_only:
        n, runs = (10000, 10) if args.research else (512, 3)
        pd.DataFrame(records(n, runs, args.seed)).to_csv(
            raw, index=False, mode="x"
        )
    render(folder)


if __name__ == "__main__":
    main()
