import pytest

import main_qkd
from cascade_error_correction_v2 import reconcile
from finite_key_parameter_estimation import serfling_remaining_error_bound
from finite_key_secret_key import binary_entropy, calculate_educational_key_budget
from qkd_pipeline import PipelineConfig, run_pipeline
from result_exports import build_export_records, build_result_row
from toeplitz_privacy_amplification import privacy_amplify, toeplitz_hash


def test_seeded_bit_generation_repeats():
    assert main_qkd.generate_random_bits(100, 17) == main_qkd.generate_random_bits(100, 17)
    assert main_qkd.generate_random_bits(100, 17) != main_qkd.generate_random_bits(100, 18)


def test_bb84_states_reproduce_bits_in_matching_basis():
    bits = [0, 1, 0, 1]
    bases = [0, 0, 1, 1]
    circuits = main_qkd.create_alice_circuits(bits, bases, bases)
    assert main_qkd.run_circuits(circuits, 0, 0, seed_simulator=23) == bits


def test_basis_sifting_keeps_only_matching_positions():
    result = main_qkd.separate_bases(
        [0, 1, 1, 0], [0, 1, 0, 1], [0, 0, 0, 1], [0, 1, 1, 1]
    )
    assert result == ([0, 1], [0, 1], [0], [1])


def test_qber_rejects_mismatched_lengths():
    with pytest.raises(ValueError):
        main_qkd.calculate_qber([0], [])
    with pytest.raises(ValueError):
        main_qkd.create_alice_circuits([0], [0], [])
    with pytest.raises(ValueError):
        main_qkd.generate_random_bits(-1)


def test_noise_inputs_are_validated():
    with pytest.raises(ValueError):
        main_qkd.create_noise_model(-0.1, 0)
    with pytest.raises(ValueError):
        main_qkd.create_noise_model(0, float("nan"))


def test_noise_statistics_match_independent_channel_expectation():
    # Qiskit depolarizing p contributes p/2 bit errors in either BB84 basis.
    # X flips additionally affect Z outcomes, but commute with X outcomes.
    n_per_basis = 600
    bits = [0] * (2 * n_per_basis)
    bases = [0] * n_per_basis + [1] * n_per_basis
    circuits = main_qkd.create_alice_circuits(bits, bases, bases)
    measured = main_qkd.run_circuits(
        circuits, 0.02, 0.01, seed_simulator=2026
    )
    z_rate = main_qkd.calculate_qber(bits[:n_per_basis], measured[:n_per_basis])
    x_rate = main_qkd.calculate_qber(bits[n_per_basis:], measured[n_per_basis:])
    expected_z = 100 * (0.01 + 0.01 - 2 * 0.01 * 0.01)
    expected_x = 100 * 0.01
    assert abs(z_rate - expected_z) < 1.0
    assert abs(x_rate - expected_x) < 1.0


def test_intercept_resend_has_expected_order_of_magnitude():
    result = run_pipeline(PipelineConfig(
        n_qubits=128, eve_enabled=True, seed=2026,
        qber_abort_threshold_percent=100, pa_output_length=None,
    ))
    # Small sample, so use a deliberately broad interval around the ~25% signature.
    observed = result["qber"]["z_full_diagnostic_percent"]
    assert 10 <= observed <= 40


def test_eve_scenario_applies_configured_noise_once(monkeypatch):
    calls = []

    def fake_run(circuits, depol, flip, seed_simulator=None):
        calls.append((depol, flip))
        return [0] * 8

    monkeypatch.setattr(main_qkd, "run_circuits", fake_run)
    main_qkd.run_experiment(
        "Eve", True, 0.02, 0.01,
        [0] * 8, [0] * 8, [0] * 8, [1] * 8,
        sample_fraction=0.25,
    )
    assert calls == [(0.0, 0.0), (0.02, 0.01)]


@pytest.mark.parametrize("error_positions", [[3], [2, 9], [1, 2, 3], [0, 4, 12, 18]])
def test_cascade_reconciles_representative_patterns(error_positions):
    alice = [i % 2 for i in range(32)]
    bob = alice.copy()
    for position in error_positions:
        bob[position] ^= 1
    corrected, corrections, parity_queries = reconcile(
        alice, bob, block_size=4, passes=6, seed=0
    )
    assert corrected == alice
    assert corrections >= len(error_positions)
    assert parity_queries >= 1


def test_cascade_reports_or_rejects_bad_inputs():
    with pytest.raises(ValueError):
        reconcile([0, 1], [0, 2])
    with pytest.raises(ValueError):
        reconcile([0], [0], block_size=0)


def test_cascade_residual_errors_are_detectable_by_key_comparison():
    alice = [i % 2 for i in range(32)]
    bob = alice.copy()
    for position in (0, 4, 12, 18):
        bob[position] ^= 1
    corrected, _, _ = reconcile(alice, bob, block_size=4, passes=6, seed=51)
    # This is a known finite-pattern limitation; callers must verify equality.
    assert corrected != alice


def test_classical_serfling_bound_contains_known_remaining_errors():
    # Population has 4 errors in 20 bits; the selected 5-bit sample sees 1.
    result = serfling_remaining_error_bound(1, 5, 15, epsilon=0.01)
    assert result["remaining_errors_upper"] >= 3
    assert 0 <= result["remaining_error_rate_upper"] <= 1


def test_binary_entropy_boundaries_and_educational_budget():
    assert binary_entropy(0) == 0
    assert binary_entropy(1) == 0
    assert binary_entropy(0.5) == pytest.approx(1.0)
    budget = calculate_educational_key_budget(100, 50, 50)
    assert budget["estimated_budget_bits"] < 0
    assert budget["positive_budget"] is False
    with pytest.raises(ValueError):
        binary_entropy(1.1)


def test_toeplitz_hash_dimensions_and_known_result():
    assert toeplitz_hash([1, 0, 1], [1, 0, 1, 1], 2) == [0, 1]
    with pytest.raises(ValueError):
        toeplitz_hash([1, 2], [0, 0, 0], 1)
    with pytest.raises(ValueError):
        toeplitz_hash([1], [0], 2)


def test_toeplitz_privacy_amplification_agreement():
    key = [1, 0, 1, 1, 0]
    alice, bob, seed = privacy_amplify(key, key.copy(), 3)
    assert alice == bob
    assert len(seed) == len(key) + 3 - 1
    with pytest.raises(ValueError):
        privacy_amplify(key, key[:-1], 3)


def test_seeded_toeplitz_demo_repeats():
    key = [0, 1, 1, 0, 1]
    first = privacy_amplify(key, key, 3, seed=12)
    second = privacy_amplify(key, key, 3, seed=12)
    assert first == second


def test_pipeline_moves_actual_sifted_data_through_ec_and_pa(monkeypatch):
    fixed_values = iter([
        [0] * 16,
        [0] * 8 + [1] * 8,
        [0] * 8 + [1] * 8,
        [0] * 16,
    ])
    monkeypatch.setattr(main_qkd, "generate_random_bits", lambda n, seed=None: next(fixed_values))
    monkeypatch.setattr(main_qkd, "create_alice_circuits", lambda *args: object())
    monkeypatch.setattr(main_qkd, "create_resend_circuits", lambda *args: object())
    monkeypatch.setattr(main_qkd, "run_circuits", lambda *args, **kwargs: [0] * 16)

    result = run_pipeline(PipelineConfig(
        n_qubits=16, sample_fraction=0.25, seed=4,
        qber_abort_threshold_percent=11, pa_output_length=4,
    ))
    assert result["status"] == "completed_educational_pipeline"
    assert result["counts"]["sifted_z"] == 8
    assert result["counts"]["sifted_x"] == 8
    assert result["error_correction"]["keys_match"] is True
    assert result["privacy_amplification_demo"]["alice_bob_match"] is True
    assert "not entropy- or proof-derived" in result["privacy_amplification_demo"]["security_claim"]


def test_pipeline_reports_requested_128_and_actual_90_toeplitz_bits(monkeypatch):
    fixed_values = iter([
        [0] * 240,
        [0] * 120 + [1] * 120,
        [0] * 120 + [1] * 120,
        [0] * 240,
    ])
    monkeypatch.setattr(main_qkd, "generate_random_bits", lambda n, seed=None: next(fixed_values))
    monkeypatch.setattr(main_qkd, "create_alice_circuits", lambda *args: object())
    monkeypatch.setattr(main_qkd, "run_circuits", lambda *args, **kwargs: [0] * 240)

    result = run_pipeline(PipelineConfig(
        n_qubits=240, sample_fraction=0.25, seed=4,
        qber_abort_threshold_percent=11, pa_output_length=128,
    ))
    pa = result["privacy_amplification_demo"]
    assert result["counts"]["sifted_z"] == 120
    assert result["parameter_estimation"]["z_remaining_bits"] == 90
    assert pa["requested_output_length"] == 128
    assert pa["actual_output_length"] == 90
    assert pa["output_length"] == 90

    result["scenario"] = "Ideal"
    row = build_result_row(result)
    exported = build_export_records([result])[0]
    assert row["PA requested bits"] == 128
    assert row["PA actual bits"] == 90
    assert exported["requested_pa_output_length"] == 128
    assert exported["actual_pa_output_length"] == 90


def test_pipeline_aborts_before_ec_when_x_qber_exceeds_threshold(monkeypatch):
    fixed_values = iter([
        [0] * 16,
        [0] * 8 + [1] * 8,
        [0] * 8 + [1] * 8,
        [0] * 16,
    ])
    monkeypatch.setattr(main_qkd, "generate_random_bits", lambda n, seed=None: next(fixed_values))
    monkeypatch.setattr(main_qkd, "create_alice_circuits", lambda *args: object())
    monkeypatch.setattr(main_qkd, "run_circuits", lambda *args, **kwargs: [0] * 8 + [1] * 8)

    def should_not_reconcile(*args, **kwargs):
        raise AssertionError("reconciliation ran after abort")

    monkeypatch.setattr("qkd_pipeline.reconcile", should_not_reconcile)
    result = run_pipeline(PipelineConfig(
        n_qubits=16, sample_fraction=0.25, seed=4,
        qber_abort_threshold_percent=11,
    ))
    assert result["status"] == "aborted"
    assert "abort threshold" in result["abort_reason"]


def test_pipeline_reports_reconciliation_failure_and_skips_hashing(monkeypatch):
    fixed_values = iter([
        [0] * 16,
        [0] * 8 + [1] * 8,
        [0] * 8 + [1] * 8,
        [0] * 16,
    ])
    monkeypatch.setattr(main_qkd, "generate_random_bits", lambda n, seed=None: next(fixed_values))
    monkeypatch.setattr(main_qkd, "create_alice_circuits", lambda *args: object())
    monkeypatch.setattr(main_qkd, "run_circuits", lambda *args, **kwargs: [0] * 16)
    monkeypatch.setattr(
        "qkd_pipeline.reconcile",
        lambda alice, bob, **kwargs: (bob[:-1] + [1], 1, 5),
    )
    result = run_pipeline(PipelineConfig(
        n_qubits=16, sample_fraction=0.25, seed=4,
        qber_abort_threshold_percent=11,
    ))
    assert result["status"] == "reconciliation_failed"
    assert result["error_correction"]["keys_match"] is False
    assert result["privacy_amplification_demo"] is None


@pytest.mark.parametrize("kwargs", [
    {"n_qubits": 0}, {"depol_prob": 1.1}, {"sample_fraction": 1.0},
    {"seed": 1.5}, {"pa_output_length": 0},
])
def test_pipeline_rejects_invalid_configuration(kwargs):
    with pytest.raises(ValueError):
        PipelineConfig(**kwargs).validate()
