"""Run and save a small reproducible four-scenario validation study."""

import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import statistics

from qkd_pipeline import PipelineConfig, run_pipeline


SCENARIOS = {
    "ideal": (False, 0.0, 0.0),
    "noise_only": (False, 0.02, 0.01),
    "eve_only": (True, 0.0, 0.0),
    "eve_plus_noise": (True, 0.02, 0.01),
}


def run_study(n_qubits: int, runs: int, seed: int, output_dir: Path) -> tuple[Path, Path]:
    if n_qubits < 32 or runs < 1:
        raise ValueError("Use at least 32 qubits and one run.")

    raw_rows = []
    raw_records = []
    for run_index in range(runs):
        for scenario_index, (name, (eve, depol, flip)) in enumerate(SCENARIOS.items()):
            run_seed = seed + 64 * (run_index * len(SCENARIOS) + scenario_index)
            config = PipelineConfig(
                n_qubits=n_qubits,
                depol_prob=depol,
                flip_prob=flip,
                eve_enabled=eve, grouped=True, interception_prob=float(eve),
                sample_fraction=0.20,
                seed=run_seed,
                pa_output_length=None,
            )
            result = run_pipeline(config)
            pe = result["parameter_estimation"] or {}
            row = {
                **result["config"], **result["counts"],
                "run": run_index + 1,
                "scenario": name,
                "seed": run_seed,
                "n_qubits": n_qubits,
                "depol_prob": depol,
                "flip_prob": flip,
                "eve_enabled": eve,
                "status": result["status"],
                "sifted_z": result["counts"]["sifted_z"],
                "sifted_x": result["counts"]["sifted_x"],
                "z_qber_full_diagnostic_percent": result["qber"]["z_full_diagnostic_percent"],
                "z_sample_qber_percent": pe.get("z_sample_qber_percent"),
                "x_qber_percent": result["qber"]["x_percent"],
                "z_error_upper_percent": pe.get("z_error_upper_percent"),
                "phase_error_proxy_upper_percent": pe.get("phase_error_proxy_upper_percent"),
                "ec_keys_match": (result["error_correction"] or {}).get("keys_match"),
                "ec_parity_queries": (result["error_correction"] or {}).get("parity_queries"),
                "abort_reason": result["abort_reason"],
            }
            raw_rows.append(row)
            raw_records.append({"row": row, "config": result["config"]})
            print(f"run {run_index + 1}/{runs} {name}: {result['status']}")

    summary = {}
    for name in SCENARIOS:
        selected = [row for row in raw_rows if row["scenario"] == name]
        summary[name] = {"runs": len(selected)}
        for metric in ("z_qber_full_diagnostic_percent", "z_sample_qber_percent", "x_qber_percent"):
            values = [row[metric] for row in selected if row[metric] is not None]
            summary[name][metric] = {
                "n": len(values),
                "mean": statistics.mean(values) if values else None,
                "sample_sd": statistics.stdev(values) if len(values) > 1 else None,
                "normal_approx_95pct_ci": (
                    [statistics.mean(values) - 1.96 * statistics.stdev(values) / len(values) ** 0.5,
                     statistics.mean(values) + 1.96 * statistics.stdev(values) / len(values) ** 0.5]
                    if len(values) >= 30 else None
                ),
            }

    output_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    csv_path = output_dir / f"validation_{stamp}.csv"
    json_path = output_dir / f"validation_{stamp}.json"
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(raw_rows[0]))
        writer.writeheader()
        writer.writerows(raw_rows)
    with json_path.open("w", encoding="utf-8") as handle:
        json.dump({
            "created_utc": stamp,
            "base_seed": seed,
            "noise_convention": "one configured end-to-end channel after Eve resend or direct transmission",
            "scientific_scope": "educational simulation; phase-error proxy and no certified key",
            "records": raw_records,
            "summary": summary,
        }, handle, indent=2)
    return csv_path, json_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--qubits", type=int, default=256)
    parser.add_argument("--runs", type=int, default=2)
    parser.add_argument("--seed", type=int, default=20261210)
    parser.add_argument("--output-dir", type=Path, default=Path("results/generated"))
    args = parser.parse_args()
    csv_path, json_path = run_study(args.qubits, args.runs, args.seed, args.output_dir)
    print(f"CSV: {csv_path}")
    print(f"JSON: {json_path}")


if __name__ == "__main__":
    main()
