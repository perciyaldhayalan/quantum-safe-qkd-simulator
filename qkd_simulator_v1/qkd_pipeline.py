"""Connected educational BB84 pipeline using the project's existing modules.

Noise probabilities describe one Alice-to-Bob channel application per signal.
When Eve is enabled, Eve's intercept/resend operation is followed by that same
single noisy channel application on Eve's resend-to-Bob leg. This is an
explicit simplified model, not a placement-independent physical channel model.
"""

from dataclasses import asdict, dataclass
import math
import random

import main_qkd
from cascade_error_correction_v2 import reconcile
from finite_key_parameter_estimation import estimate_bb84_parameters
from finite_key_secret_key import calculate_educational_key_budget
from toeplitz_privacy_amplification import privacy_amplify


@dataclass(frozen=True)
class PipelineConfig:
    n_qubits: int = 1000
    depol_prob: float = 0.0
    flip_prob: float = 0.0
    eve_enabled: bool = False
    sample_fraction: float = 0.20
    seed: int | None = 12345
    qber_abort_threshold_percent: float = 11.0
    epsilon_total: float = 1e-6
    cascade_block_size: int = 8
    cascade_passes: int = 6
    pa_output_length: int | None = 128

    phase_prob: float = 0.0
    interception_prob: float = 1.0
    grouped: bool = False

    def validate(self):
        if type(self.eve_enabled) is not bool or type(self.grouped) is not bool:
            raise ValueError("Scenario flags must be boolean.")
        if type(self.n_qubits) is not int or self.n_qubits < 4:
            raise ValueError("n_qubits must be an integer of at least 4.")
        for name, value in (
            ("phase_prob", self.phase_prob),
            ("interception_prob", self.interception_prob),
            ("depol_prob", self.depol_prob),
            ("flip_prob", self.flip_prob),
        ):
            if (
                type(value) not in (int, float)
                or not math.isfinite(value)
                or not 0 <= value <= 1
            ):
                raise ValueError(f"{name} must be between 0 and 1.")
        if (
            not isinstance(self.sample_fraction, (int, float))
            or not math.isfinite(self.sample_fraction)
            or not 0 < self.sample_fraction < 1
        ):
            raise ValueError("sample_fraction must be between 0 and 1.")
        if (
            not isinstance(self.qber_abort_threshold_percent, (int, float))
            or not math.isfinite(self.qber_abort_threshold_percent)
            or not 0 <= self.qber_abort_threshold_percent <= 100
        ):
            raise ValueError("QBER abort threshold must be between 0 and 100 percent.")
        if (
            not isinstance(self.epsilon_total, (int, float))
            or not math.isfinite(self.epsilon_total)
            or not 0 < self.epsilon_total < 1
        ):
            raise ValueError("epsilon_total must be between 0 and 1.")
        if (
            type(self.cascade_block_size) is not int
            or type(self.cascade_passes) is not int
            or self.cascade_block_size < 1
            or self.cascade_passes < 1
        ):
            raise ValueError("Cascade block size and pass count must be positive.")
        if self.seed is not None and (
            type(self.seed) is not int or not 0 <= self.seed < 2**31
        ):
            raise ValueError("Use an integer seed from 0 to 2147483647 or None.")
        if self.pa_output_length is not None and (
            type(self.pa_output_length) is not int or self.pa_output_length < 1
        ):
            raise ValueError("PA demonstration output length must be positive.")


def run_pipeline(config: PipelineConfig) -> dict:
    """Run one connected simulation; report aborts and reconciliation failures."""
    config.validate()
    seed = config.seed

    alice_bits = main_qkd.generate_random_bits(
        config.n_qubits, None if seed is None else seed
    )
    alice_bases = main_qkd.generate_random_bits(
        config.n_qubits, None if seed is None else seed + 1
    )
    bob_bases = main_qkd.generate_random_bits(
        config.n_qubits, None if seed is None else seed + 2
    )
    eve_bases = main_qkd.generate_random_bits(
        config.n_qubits, None if seed is None else seed + 3
    )

    rng = random.Random(None if seed is None else seed + 9)
    intercepted = [
        i
        for i in range(config.n_qubits)
        if config.eve_enabled and rng.random() < config.interception_prob
    ]

    def measure(bits, bases, targets, noisy, offset):
        depol = config.depol_prob if noisy else 0.0
        flip = config.flip_prob if noisy else 0.0
        phase = config.phase_prob if noisy else 0.0
        sim_seed = None if seed is None else seed + offset
        if config.grouped or phase:
            return main_qkd.measure_groups(
                bits, bases, targets, depol, flip, phase, sim_seed
            )
        circuits = main_qkd.create_alice_circuits(bits, bases, targets)
        return main_qkd.run_circuits(circuits, depol, flip, seed_simulator=sim_seed)

    bits, bases = alice_bits.copy(), alice_bases.copy()
    if intercepted:
        measured = measure(
            *[[values[i] for i in intercepted] for values in (bits, bases, eve_bases)],
            False,
            16,
        )
        for i, value in zip(intercepted, measured):
            bits[i], bases[i] = value, eve_bases[i]
    bob_bits = measure(bits, bases, bob_bases, True, 32)
    z_alice, z_bob, x_alice, x_bob = main_qkd.separate_bases(
        alice_bits, alice_bases, bob_bases, bob_bits
    )
    z_qber = main_qkd.calculate_qber(z_alice, z_bob)
    x_qber = main_qkd.calculate_qber(x_alice, x_bob)

    result = {
        "config": asdict(config),
        "status": "parameter_estimation",
        "abort_reason": None,
        "counts": {
            "transmitted": config.n_qubits,
            "intercepted": len(intercepted),
            "alice_z": alice_bases.count(0),
            "bob_z": bob_bases.count(0),
            "z_errors": sum(a != b for a, b in zip(z_alice, z_bob)),
            "x_errors": sum(a != b for a, b in zip(x_alice, x_bob)),
            "sifted_z": len(z_alice),
            "sifted_x": len(x_alice),
        },
        "qber": {"z_full_diagnostic_percent": z_qber, "x_percent": x_qber},
        "parameter_estimation": None,
        "educational_key_budget": None,
        "error_correction": None,
        "privacy_amplification_demo": None,
    }

    if len(z_alice) < 2:
        result.update(status="aborted", abort_reason="Too few sifted Z bits to sample.")
        return result
    if not x_alice:
        result.update(
            status="aborted",
            abort_reason="No sifted X bits for the educational phase-error proxy.",
        )
        return result

    sample = main_qkd.sample_z_key(
        z_alice,
        z_bob,
        config.sample_fraction,
        seed=None if seed is None else seed + 6,
    )
    remaining_alice = sample["alice_remaining"]
    remaining_bob = sample["bob_remaining"]
    x_errors = sum(a != b for a, b in zip(x_alice, x_bob))
    estimates = estimate_bb84_parameters(
        z_sample_errors=sample["sample_errors"],
        z_sample_size=sample["sample_size"],
        z_remaining_size=len(remaining_alice),
        x_test_errors=x_errors,
        x_test_size=len(x_alice),
        epsilon_total=config.epsilon_total,
    )
    phase = estimates["x_phase_error_proxy"]
    z_bound = estimates["z_bit_error_bound"]
    budget = calculate_educational_key_budget(
        remaining_z_bits=len(remaining_alice),
        z_bit_error_upper_percent=100 * z_bound["remaining_error_rate_upper"],
        phase_error_upper_percent=100 * phase["remaining_error_rate_upper"],
    )
    result["parameter_estimation"] = {
        "z_sample_size": sample["sample_size"],
        "z_sample_errors": sample["sample_errors"],
        "z_sample_qber_percent": sample["sample_qber"],
        "z_remaining_bits": len(remaining_alice),
        "x_test_size": len(x_alice),
        "x_test_errors": x_errors,
        "x_qber_percent": x_qber,
        "z_error_upper_percent": 100 * z_bound["remaining_error_rate_upper"],
        "phase_error_proxy_upper_percent": 100 * phase["remaining_error_rate_upper"],
        "epsilon_total": config.epsilon_total,
    }
    result["educational_key_budget"] = budget

    observed_rates = [sample["sample_qber"]]
    if x_qber is not None:
        observed_rates.append(x_qber)
    if max(observed_rates) > config.qber_abort_threshold_percent:
        result.update(
            status="aborted",
            abort_reason=(
                "Observed sample QBER exceeded the configured educational "
                "abort threshold. Error correction and hashing were skipped."
            ),
        )
        return result

    corrected_bob, corrections, parity_queries = reconcile(
        remaining_alice,
        remaining_bob,
        block_size=config.cascade_block_size,
        passes=config.cascade_passes,
        seed=None if seed is None else seed + 7,
    )
    matched = remaining_alice == corrected_bob
    result["error_correction"] = {
        "corrections": corrections,
        "parity_queries": parity_queries,
        "parity_queries_are_not_a_proven_leakage_bound": True,
        "keys_match": matched,
        "remaining_errors": sum(a != b for a, b in zip(remaining_alice, corrected_bob)),
    }
    if not matched:
        result.update(
            status="reconciliation_failed",
            abort_reason="Cascade-inspired reconciliation did not make the keys agree; hashing was skipped.",
        )
        return result

    if config.pa_output_length is not None:
        # A Toeplitz map from n input bits to m output bits requires m <= n.
        # Keep the user's request in the report while capping the valid matrix size.
        output_length = min(config.pa_output_length, len(remaining_alice))
        final_a, final_b, public_seed = privacy_amplify(
            remaining_alice,
            corrected_bob,
            output_length,
            seed=None if seed is None else seed + 8,
        )
        result["privacy_amplification_demo"] = {
            "requested_output_length": config.pa_output_length,
            "actual_output_length": output_length,
            # Backward-compatible name retained for existing consumers.
            "output_length": output_length,
            "alice_bob_match": final_a == final_b,
            "public_seed_length": len(public_seed),
            "security_claim": "Demonstration only; output length is not entropy- or proof-derived.",
        }
    result["status"] = "completed_educational_pipeline"
    return result
