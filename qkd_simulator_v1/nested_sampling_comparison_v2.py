import random

import main_qkd
from finite_key_parameter_estimation import estimate_bb84_parameters
from finite_key_secret_key import calculate_educational_key_budget


# ==========================================================
# BB84 NESTED Z-BASIS SAMPLING COMPARISON - VERSION 2
# ==========================================================
# Fixed transmission size: 10,000 qubits
# Nested Z sampling: 10%, 20%, 30%, 40%
# Channel conditions: Ideal, Noise only, Eve only, Eve + Noise
#
# For each channel condition:
#   1. Simulate the quantum channel once.
#   2. Randomly permute the matched Z-basis positions once.
#   3. Use nested prefixes of that SAME permutation:
#        10% sample is contained in 20%
#        20% sample is contained in 30%
#        30% sample is contained in 40%
#   4. Reuse the same X-basis test data at every sampling fraction.
#
# This makes the comparison more controlled than drawing a fresh
# independent sample at each percentage.
#
# SECURITY NOTICE:
# These are educational estimates only. The classical Z-bit bound,
# X-to-Z phase-error proxy, and key budget are not a complete,
# composable, or security-certified finite-key BB84 proof.


TRANSMISSION_SIZE = 10_000
SAMPLING_FRACTIONS = [0.10, 0.20, 0.30, 0.40]
TOTAL_EPSILON = 1e-6
ERROR_CORRECTION_EFFICIENCY = 1.16
ILLUSTRATIVE_RESERVE_BITS = 60
SAMPLING_SEED = 20261209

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


def percent(value):
    return f"{value:.2f}%"


def simulate_channel_once(name, eve_enabled, depol_prob, flip_prob,
                          alice_bits, alice_bases, bob_bases, eve_bases):
    """Run one channel condition using the existing BB84 simulator."""

    print(f"\nSimulating channel condition once: {name}")

    if eve_enabled:
        eve_circuits = main_qkd.create_alice_circuits(
            alice_bits, alice_bases, eve_bases
        )
        # Noise is the single end-to-end channel and is applied after Eve resends.
        eve_bits = main_qkd.run_circuits(eve_circuits, 0.0, 0.0)
        bob_circuits = main_qkd.create_resend_circuits(
            eve_bits, eve_bases, bob_bases
        )
    else:
        bob_circuits = main_qkd.create_alice_circuits(
            alice_bits, alice_bases, bob_bases
        )

    bob_results = main_qkd.run_circuits(bob_circuits, depol_prob, flip_prob)

    z_alice, z_bob, x_alice, x_bob = main_qkd.separate_bases(
        alice_bits, alice_bases, bob_bases, bob_results
    )

    return {
        "z_alice": list(z_alice),
        "z_bob": list(z_bob),
        "x_alice": list(x_alice),
        "x_bob": list(x_bob),
    }


def analyse_nested_samples(dataset, condition_seed):
    """Analyse nested samples from one shared random Z-position ordering."""

    z_alice = dataset["z_alice"]
    z_bob = dataset["z_bob"]
    x_alice = dataset["x_alice"]
    x_bob = dataset["x_bob"]

    if len(z_alice) != len(z_bob):
        raise ValueError("Alice and Bob Z-basis sifted keys have different lengths.")
    if len(x_alice) != len(x_bob):
        raise ValueError("Alice and Bob X-basis test strings have different lengths.")

    z_total = len(z_alice)
    x_errors = sum(a != b for a, b in zip(x_alice, x_bob))
    x_qber = (x_errors / len(x_alice)) if x_alice else 0.0

    # One random ordering is used for every sampling fraction.
    ordering = list(range(z_total))
    random.Random(condition_seed).shuffle(ordering)

    results = []
    previous_sample_size = 0

    for fraction in SAMPLING_FRACTIONS:
        sample_size = int(z_total * fraction)
        sample_positions = ordering[:sample_size]

        # The sample is the prefix of the shared ordering.
        # Therefore all smaller samples are subsets of larger samples.
        sample_errors = sum(
            z_alice[index] != z_bob[index]
            for index in sample_positions
        )

        remaining_size = z_total - sample_size

        estimates = estimate_bb84_parameters(
            z_sample_errors=sample_errors,
            z_sample_size=sample_size,
            z_remaining_size=remaining_size,
            x_test_errors=x_errors,
            x_test_size=len(x_alice),
            epsilon_total=TOTAL_EPSILON,
        )

        z_sample_qber = (
            sample_errors / sample_size * 100 if sample_size else 0.0
        )
        z_upper = (
            estimates["z_bit_error_bound"]["remaining_error_rate_upper"] * 100
        )
        phase_upper = (
            estimates["x_phase_error_proxy"]["remaining_error_rate_upper"] * 100
        )

        budget = calculate_educational_key_budget(
            remaining_z_bits=remaining_size,
            z_bit_error_upper_percent=z_upper,
            phase_error_upper_percent=phase_upper,
            error_correction_efficiency=ERROR_CORRECTION_EFFICIENCY,
            finite_size_reserve_bits=ILLUSTRATIVE_RESERVE_BITS,
        )

        results.append({
            "fraction": fraction,
            "z_sifted": z_total,
            "z_sample": sample_size,
            "z_errors": sample_errors,
            "z_sample_qber": z_sample_qber,
            "z_remaining": remaining_size,
            "z_upper": z_upper,
            "x_sifted": len(x_alice),
            "x_errors": x_errors,
            "x_qber": x_qber * 100,
            "phase_upper": phase_upper,
            "budget": budget["estimated_budget_bits"],
            "newly_added_sample_bits": sample_size - previous_sample_size,
        })
        previous_sample_size = sample_size

    return results


def run_comparison():
    print("=" * 124)
    print("BB84 NESTED Z-BASIS SAMPLING-FRACTION COMPARISON - VERSION 2")
    print("=" * 124)
    print(f"Transmission size: {TRANSMISSION_SIZE:,} qubits")
    print("Nested sampling fractions:", ", ".join(
        f"{fraction:.0%}" for fraction in SAMPLING_FRACTIONS
    ))
    print(f"Total epsilon: {TOTAL_EPSILON}")
    print("Each channel condition is simulated once.")
    print("A single random Z-position ordering is reused for nested samples.")
    print("The X-basis test data remain identical across sampling fractions.")
    print("No cryptographic key is generated or certified.")

    # Shared random choices across the four channel conditions.
    alice_bits = main_qkd.generate_random_bits(TRANSMISSION_SIZE)
    alice_bases = main_qkd.generate_random_bits(TRANSMISSION_SIZE)
    bob_bases = main_qkd.generate_random_bits(TRANSMISSION_SIZE)
    eve_bases = main_qkd.generate_random_bits(TRANSMISSION_SIZE)

    all_results = {}

    for index, (name, eve, depol, flip) in enumerate(EXPERIMENTS):
        dataset = simulate_channel_once(
            name, eve, depol, flip,
            alice_bits, alice_bases, bob_bases, eve_bases
        )
        all_results[name] = analyse_nested_samples(
            dataset, SAMPLING_SEED + index
        )

    print("\n" + "=" * 124)
    print("COMPARISON TABLE")
    print("=" * 124)

    header = (
        f"{'Condition':<17}"
        f"{'Sample':>8}"
        f"{'Z sample':>10}"
        f"{'Added':>8}"
        f"{'Z remain':>10}"
        f"{'Sample QBER':>13}"
        f"{'Z upper':>11}"
        f"{'X QBER':>10}"
        f"{'Phase proxy':>13}"
        f"{'Budget':>12}"
    )
    print(header)
    print("-" * len(header))

    for name, rows in all_results.items():
        for row in rows:
            print(
                f"{name:<17}"
                f"{row['fraction']:>7.0%}"
                f"{row['z_sample']:>10}"
                f"{row['newly_added_sample_bits']:>8}"
                f"{row['z_remaining']:>10}"
                f"{percent(row['z_sample_qber']):>13}"
                f"{percent(row['z_upper']):>11}"
                f"{percent(row['x_qber']):>10}"
                f"{percent(row['phase_upper']):>13}"
                f"{(str(row['budget']) + ' bits'):>12}"
            )
        print("-" * len(header))

    print("\n" + "=" * 124)
    print("NESTED-SAMPLING CHECK")
    print("=" * 124)
    print("Within each channel condition:")
    print("- The 10% sample is contained in the 20% sample.")
    print("- The 20% sample is contained in the 30% sample.")
    print("- The 30% sample is contained in the 40% sample.")
    print("- 'Added' shows only the new Z bits revealed at that step.")
    print("- The sample QBER can move up or down as new bits are added.")
    print("- The phase-error proxy may change because the remaining Z size changes,")
    print("  even though the observed X-basis data do not change.")

    print("\nSECURITY LIMITATION")
    print("These estimates are educational, not a complete composable BB84 proof.")
    print("The phase-error estimate is an X-to-Z proxy, not a certified quantum bound.")
    print("The educational key budget must not be interpreted as a secure key length.")

    print("\nEXPERIMENT COMPLETED.")


if __name__ == "__main__":
    run_comparison()
