from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

import main_qkd
from qkd_pipeline import PipelineConfig, run_pipeline
from study import main, records, summarize
from finite_key_secret_key import calculate_educational_key_budget
from finite_key_parameter_estimation import serfling_remaining_error_bound
from toeplitz_privacy_amplification import toeplitz_hash


@pytest.mark.parametrize("render_only", [False, True])
def test_study_file_guard(tmp_path, monkeypatch, capsys, render_only):
    raw = tmp_path / "raw.csv"
    argv = ["study.py", "--output", str(tmp_path)]
    if render_only:
        argv.append("--render-only")
    else:
        raw.write_text("original")
    monkeypatch.setattr("sys.argv", argv)
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 2
    assert str(raw) in capsys.readouterr().err
    assert not raw.exists() if render_only else raw.read_text() == "original"


def test_mismatch():
    n = 4096
    values = main_qkd.measure_groups([0] * n, [0] * n, [1] * n, 0, 0, 0, 73)
    assert abs(sum(values) - n / 2) < 5 * (n * 0.25) ** 0.5


@pytest.mark.parametrize(
    "kwargs,z,x",
    [
        ({}, 0, 0),
        (dict(phase_prob=1), 0, 1),
        (dict(flip_prob=1), 1, 0),
        (dict(depol_prob=0.4), 0.2, 0.2),
        (dict(eve_enabled=True, interception_prob=0.5), 0.125, 0.125),
        (dict(eve_enabled=True), 0.25, 0.25),
    ],
)
def test_grouped(kwargs, z, x):
    c = PipelineConfig(
        n_qubits=8192, seed=88, grouped=True, pa_output_length=None, **kwargs
    )
    result = run_pipeline(c)
    assert result == run_pipeline(c)
    counts = result["counts"]
    for basis, p in zip("zx", (z, x)):
        n = counts["sifted_" + basis]
        assert abs(n - 2048) < 5 * (8192 * 0.25 * 0.75) ** 0.5
        assert abs(counts[basis + "_errors"] - n * p) <= 5 * (n * p * (1 - p)) ** 0.5


@pytest.mark.parametrize(
    "kwargs",
    [dict(seed=-1), dict(phase_prob=1.1), dict(interception_prob=float("nan"))],
)
def test_config(kwargs):
    with pytest.raises(ValueError):
        PipelineConfig(**kwargs).validate()


def test_sample_exclusion():
    import random

    positions = set(random.Random(8).sample(range(20), 5))
    bits = [int(i in positions) for i in range(20)]
    sample = main_qkd.sample_z_key(bits, [0] * 20, 0.25, seed=8)
    assert sample["sample_errors"] == 5 and sample["alice_remaining"] == [0] * 15


def test_budget_and_counts():
    assert calculate_educational_key_budget(1000, 100, 100)["estimated_budget_bits"] < 0
    with pytest.raises(ValueError):
        serfling_remaining_error_bound(0.5, 10, 20, 0.01)
    with pytest.raises(ValueError):
        toeplitz_hash([1.0], [1], 1)


def test_published_study():
    folder = Path(__file__).parents[1] / "results" / "research"
    raw = pd.read_csv(folder / "raw.csv")
    assert len(raw) == 290 and raw.experiment.is_unique and raw.seed.is_unique
    assert raw.transmitted.sum() == 2_775_000
    assert raw.groupby(["study", "setting"]).size().eq(10).all()
    assert (raw.sifted == raw.sifted_z + raw.sifted_x).all()
    assert (raw.remaining + raw.sample_size == raw.sifted_z).all()
    for basis in ("z", "x"):
        counts = raw["sifted_" + basis]
        errors = raw[basis + "_errors"]
        assert errors.between(0, counts).all()
        assert (raw[basis] - 100 * errors / counts).abs().lt(1e-10).all()
    pd.testing.assert_frame_equal(
        summarize(raw), pd.read_csv(folder / "summary.csv"), atol=1e-10, rtol=1e-10
    )


def test_statistics():
    data = pd.DataFrame(records(256, 2, 37))
    assert data.experiment.is_unique
    data = data.iloc[:2].copy()
    data["z"] = [1.0, 3.0]
    row = summarize(data).iloc[0]
    assert row["mean"] == 2 and row.population_sd == 1
    assert row.sample_sd == pytest.approx(2**0.5)
    assert row.se == 1 and pd.isna(row.ci_low)


def test_dashboard():
    app = AppTest.from_file(
        str(Path(__file__).parents[1] / "app.py"), default_timeout=60
    ).run()
    app.button[0].click().run()
    assert not app.exception and not app.error
    assert len(app.dataframe[0].value) == 4
    app.text_input[0].set_value("bad")
    app.button[0].click().run()
    assert app.error and not app.exception


def test_no_shifted_aer_shot_reuse():
    def noisy(seed):
        return main_qkd.measure_groups(
            [0] * 1000, [0] * 1000, [0] * 1000, 0.2, 0, 0, seed
        )

    assert noisy(100)[64:] != noisy(164)[:-64]
