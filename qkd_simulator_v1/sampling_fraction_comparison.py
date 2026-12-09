import main_qkd
from finite_key_parameter_estimation import estimate_bb84_parameters
from finite_key_secret_key import calculate_educational_key_budget


# ==========================================================
# BB84 SAMPLING-FRACTION COMPARISON EXPERIMENT
# ==========================================================
# Fixed transmission size: 10,000 qubits
# Z-basis sampling fractions: 10%, 20%, 30%, and 40%
# Channel conditions: Ideal, Noise only, Eve only, Eve + Noise
#
# Important design choice:
# For each channel condition, quantum measurements are simulated
# ONCE. The same resulting Z/X sifted data is then reused for all
# four sampling fractions. This makes the sampling-fraction
# comparison fair: only the amount of Z data revealed changes.
#
# The existing main_qkd.py simulator and channel functions are
# imported and reused; this file does not modify them.
#
# SECURITY NOTICE:
# The Z-bit bound is an educational classical sampling estimate.
# The X-to-Z phase-error estimate and key budget are NOT a
# composable or certified finite-key BB84 security proof.


TRANSMISSION_SIZE = 10_000
SAMPLING_FRACTIONS = [0.10, 0.20, 0.30, 0.40]
TOTAL_EPSILON = 1e-6
ERROR_CORRECTION_EFFICIENCY = 1.16
ILLUSTRATIVE_RESERVE_BITS = 60

EXPERIMENTS = [
    ("A - Ideal", False, 0.0, 0.0),
    ("B - Noise only", False, main_qkd.DEPOL_PROB, main_qkd.BIT_FLIP_PROB),
    ("C - Eve only", True, 0.0, 0.0),
    (
        "D - Eve + Noise",
        True,
        main_qkd.DEPOL_PROB,
        main_qkd.BIT_FLIP_PROB,
    ),
]


def percentage(value):
    return f"{value:.2f}%"


def simulate_channel_once(name, eve_enabled, depol_prob, flip_prob,
                          alice_bits, alice_bases, bob_bases, eve_bases):
    """Reuse the existing simulator functions to produce one sifted dataset."""

    print(f"\nSimulating channel condition once: {name}")

    if eve_enabled:
        eve_circuits = main_qkd.create_alice_circuits(
            alice_bits, alice_bases, eve_bases
        )
        eve_bits = main_qkd.run_circuits(
            eve_circuits, depol_prob, flip_prob
        )
        bob_circuits = main_qkd.create_resend_circuits(
            eve_bits, eve_bases, bob_bases
        )
    else:
        bob_circuits = main_qkd.create_alice_circuits(
            alice_bits, alice_bases, bob_bases
        )

    bob_results = main_qkd.run_circuits(
        bob_circuits, depol_prob, flip_prob
    )

    z_alice, z_bob, x_alice, x_bob = main_qkd.separate_bases(
        alice_bits, alice_bases, bob_bases, bob_results
    )

    return {
        "z_alice": z_alice,
        "z_bob": z_bob,
        "x_alice": x_alice,
        "x_bob": x_bob,
        "z_qber": main_qkd.calculate_qber(z_alice, z_bob),
        "x_qber": main_qkd.calculate_qber(x_alice, x_bob),
    }


def analyse_sampling_fraction(dataset, fraction):
    """Reveal the requested fraction of Z bits and estimate the budget."""

    z_sample = main_qkd.sample_z_key(
        dataset["z_alice"],
        dataset["z_bob"],
        sample_fraction=fraction,
    )

    z_remaining = len(z_sample["alice_remaining"])

    estimates = estimate_bb84_parameters(
        z_sample_errors=z_sample["sample_errors"],
        z_sample_size=z_sample["sample_size"],
        z_remaining_size=z_remaining,
        x_test_errors=sum(
            a != b for a, b in zip(dataset["x_alice"], dataset["x_bob"])
        ),
        x_test_size=len(dataset["x_alice"]),
        epsilon_total=TOTAL_EPSILON,
    )

    z_upper = (
        estimates["z_bit_error_bound"]["remaining_error_rate_upper"] * 100
    )
    phase_upper = (
        estimates["x_phase_error_proxy"]["remaining_error_rate_upper"] * 100
    )

    budget = calculate_educational_key_budget(
        remaining_z_bits=z_remaining,
        z_bit_error_upper_percent=z_upper,
        phase_error_upper_percent=phase_upper,
        error_correction_efficiency=ERROR_CORRECTION_EFFICIENCY,
        finite_size_reserve_bits=ILLUSTRATIVE_RESERVE_BITS,
    )

    return {
        "fraction": fraction,
        "z_sifted": len(dataset["z_alice"]),
        "z_sample_size": z_sample["sample_size"],
        "z_sample_errors": z_sample["sample_errors"],
        "z_sample_qber": z_sample["sample_qber"],
        "z_remaining": z_remaining,
        "z_upper": z_upper,
        "x_sifted": len(dataset["x_alice"]),
        "x_qber": dataset["x_qber"],
        "phase_upper": phase_upper,
        "budget": budget["estimated_budget_bits"],
    }


def run_comparison():
    print("=" * 118)
    print("BB84 Z-BASIS SAMPLING-FRACTION COMPARISON")
    print("=" * 118)
    print(f"Transmission size: {TRANSMISSION_SIZE:,} qubits")
    print("Sampling fractions:", ", ".join(f"{x:.0%}" for x in SAMPLING_FRACTIONS))
    print(f"Total epsilon: {TOTAL_EPSILON}")
    print(
        "Each channel condition is measured once; its same sifted data "
        "is reused at every sampling fraction."
    )
    print("No cryptographic key is generated or certified.")

    # Shared random bit and basis choices across all four conditions.
    alice_bits = main_qkd.generate_random_bits(TRANSMISSION_SIZE)
    alice_bases = main_qkd.generate_random_bits(TRANSMISSION_SIZE)
    bob_bases = main_qkd.generate_random_bits(TRANSMISSION_SIZE)
    eve_bases = main_qkd.generate_random_bits(TRANSMISSION_SIZE)

    all_results = {}

    for name, eve, depol, flip in EXPERIMENTS:
        dataset = simulate_channel_once(
            name, eve, depol, flip,
            alice_bits, alice_bases, bob_bases, eve_bases
        )

        condition_results = []
        for fraction in SAMPLING_FRACTIONS:
            result = analyse_sampling_fraction(dataset, fraction)
            result["name"] = name
            condition_results.append(result)

        all_results[name] = condition_results

    print("\n" + "=" * 118)
    print("COMPARISON TABLE")
    print("=" * 118)

    header = (
        f"{'Condition':<17}"
        f"{'Sample':>9}"
        f"{'Z sample':>10}"
        f"{'Z remain':>10}"
        f"{'Sample QBER':>13}"
        f"{'Z upper':>11}"
        f"{'X QBER':>10}"
        f"{'Phase proxy':>13}"
        f"{'Budget':>12}"
    )
    print(header)
    print("-" * len(header))

    for name, condition_results in all_results.items():
        for result in condition_results:
            print(
                f"{name:<17}"
                f"{result['fraction']:>8.0%}"
                f"{result['z_sample_size']:>10}"
                f"{result['z_remaining']:>10}"
                f"{percentage(result['z_sample_qber']):>13}"
                f"{percentage(result['z_upper']):>11}"
                f"{percentage(result['x_qber']):>10}"
                f"{percentage(result['phase_upper']):>13}"
                f"{(str(result['budget']) + ' bits'):>12}"
            )
        print("-" * len(header))

    print("\n" + "=" * 118)
    print("INTERPRETATION")
    print("=" * 118)
    print("1. Increasing the sample fraction sacrifices more Z-basis bits.")
    print("2. A larger random sample generally tightens the classical Z-bit-error bound.")
    print("3. The X-basis data are unchanged across sampling fractions in this experiment.")
    print("4. Therefore, the phase-error proxy is expected to remain the same")
    print("   across fractions within each channel condition.")
    print("5. Compare the educational budgets as model outputs only; they are")
    print("   not secure-key lengths and are not security-certified.")
    print("\nEXPERIMENT COMPLETED.")


if __name__ == "__main__":
    run_comparison()
