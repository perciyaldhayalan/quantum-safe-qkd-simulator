import random
import statistics

import main_qkd
from finite_key_parameter_estimation import estimate_bb84_parameters
from finite_key_secret_key import calculate_educational_key_budget


# ==========================================================
# BB84 STATISTICAL VALIDATION: 10 RUNS
# ==========================================================
# Each run transmits 10,000 qubits.
# Z-basis sample fraction: 30%.
# Four conditions: Ideal, Noise only, Eve only, Eve + Noise.
#
# Within each run, the same Alice bits/bases and Bob bases are
# reused across the four channel conditions. Each condition is
# simulated separately.
#
# Results reported: mean and population standard deviation
# across 10 runs.
#
# SECURITY LIMITATION:
# The Z-error bound is an educational classical sampling estimate.
# The X-to-Z phase-error estimate is only a proxy. The key budget
# is not a composable or certified BB84 secure-key length.


TRANSMISSION_SIZE = 10_000
NUMBER_OF_RUNS = 10
Z_SAMPLE_FRACTION = 0.30
TOTAL_EPSILON = 1e-6
ERROR_CORRECTION_EFFICIENCY = 1.16
ILLUSTRATIVE_RESERVE_BITS = 60
BASE_SEED = 20261210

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

METRICS = [
    ("Z QBER", "z_qber"),
    ("X QBER", "x_qber"),
    ("Z sample QBER", "z_sample_qber"),
    ("Z error upper bound", "z_upper"),
    ("Phase-error proxy", "phase_upper"),
    ("Remaining Z bits", "z_remaining"),
    ("Educational key budget", "budget"),
]


def qber_fraction(alice, bob):
    if len(alice) == 0:
        return 0.0
    return sum(a != b for a, b in zip(alice, bob)) / len(alice)


def simulate_condition(
    name,
    eve_enabled,
    depol_prob,
    flip_prob,
    alice_bits,
    alice_bases,
    bob_bases,
    eve_bases,
    run_seed,
):
    """Run one of the four channel conditions once."""

    if eve_enabled:
        eve_circuits = main_qkd.create_alice_circuits(
            alice_bits, alice_bases, eve_bases
        )
        eve_bits = main_qkd.run_circuits(
            eve_circuits, 0.0, 0.0,
            seed_simulator=run_seed + 1,
        )
        bob_circuits = main_qkd.create_resend_circuits(
            eve_bits, eve_bases, bob_bases
        )
    else:
        bob_circuits = main_qkd.create_alice_circuits(
            alice_bits, alice_bases, bob_bases
        )

    bob_results = main_qkd.run_circuits(
        bob_circuits, depol_prob, flip_prob,
        seed_simulator=run_seed + 2,
    )

    z_alice, z_bob, x_alice, x_bob = main_qkd.separate_bases(
        alice_bits, alice_bases, bob_bases, bob_results
    )

    # A reproducible random subset of the Z positions is revealed.
    # A distinct deterministic seed is used for each run/condition.
    z_count = len(z_alice)
    sample_size = int(z_count * Z_SAMPLE_FRACTION)
    ordering = list(range(z_count))
    random.Random(run_seed).shuffle(ordering)
    sample_positions = ordering[:sample_size]
    remaining_positions = ordering[sample_size:]

    sample_errors = sum(
        z_alice[i] != z_bob[i] for i in sample_positions
    )
    remaining_size = len(remaining_positions)
    x_errors = sum(a != b for a, b in zip(x_alice, x_bob))

    estimates = estimate_bb84_parameters(
        z_sample_errors=sample_errors,
        z_sample_size=sample_size,
        z_remaining_size=remaining_size,
        x_test_errors=x_errors,
        x_test_size=len(x_alice),
        epsilon_total=TOTAL_EPSILON,
    )

    z_upper = (
        estimates["z_bit_error_bound"]["remaining_error_rate_upper"] * 100
    )
    phase_upper = (
        estimates["x_phase_error_proxy"]["remaining_error_rate_upper"] * 100
    )

    budget_result = calculate_educational_key_budget(
        remaining_z_bits=remaining_size,
        z_bit_error_upper_percent=z_upper,
        phase_error_upper_percent=phase_upper,
        error_correction_efficiency=ERROR_CORRECTION_EFFICIENCY,
        finite_size_reserve_bits=ILLUSTRATIVE_RESERVE_BITS,
    )

    return {
        "z_qber": qber_fraction(z_alice, z_bob) * 100,
        "x_qber": qber_fraction(x_alice, x_bob) * 100,
        "z_sample_qber": (
            sample_errors / sample_size * 100 if sample_size else 0.0
        ),
        "z_upper": z_upper,
        "phase_upper": phase_upper,
        "z_remaining": remaining_size,
        "budget": budget_result["estimated_budget_bits"],
        "z_sifted": z_count,
        "z_sample_size": sample_size,
        "x_sifted": len(x_alice),
    }


def mean_and_sd(values):
    if not values:
        return 0.0, 0.0
    mean_value = statistics.mean(values)
    sd_value = statistics.pstdev(values) if len(values) > 1 else 0.0
    return mean_value, sd_value


def main():
    print("=" * 112)
    print("BB84 STATISTICAL VALIDATION - 10 INDEPENDENT RUNS")
    print("=" * 112)
    print(f"Transmitted qubits per run: {TRANSMISSION_SIZE:,}")
    print(f"Number of runs: {NUMBER_OF_RUNS}")
    print(f"Z-basis sample fraction: {Z_SAMPLE_FRACTION:.0%}")
    print(f"Total epsilon: {TOTAL_EPSILON}")
    print("All four channel conditions are tested in every run.")
    print("No cryptographic key is generated or certified.")

    results = {
        name: {metric_key: [] for _, metric_key in METRICS}
        for name, _, _, _ in EXPERIMENTS
    }
    sifted_counts = {
        name: {"z": [], "sample": [], "x": []}
        for name, _, _, _ in EXPERIMENTS
    }

    for run_number in range(1, NUMBER_OF_RUNS + 1):
        run_seed = BASE_SEED + run_number
        random.seed(run_seed)

        # Shared preparation choices within this run.
        alice_bits = main_qkd.generate_random_bits(TRANSMISSION_SIZE, run_seed)
        alice_bases = main_qkd.generate_random_bits(TRANSMISSION_SIZE, run_seed + 1)
        bob_bases = main_qkd.generate_random_bits(TRANSMISSION_SIZE, run_seed + 2)
        eve_bases = main_qkd.generate_random_bits(TRANSMISSION_SIZE, run_seed + 3)

        print(f"\nRun {run_number}/{NUMBER_OF_RUNS}")

        for condition_index, (name, eve, depol, flip) in enumerate(EXPERIMENTS):
            measurement = simulate_condition(
                name,
                eve,
                depol,
                flip,
                alice_bits,
                alice_bases,
                bob_bases,
                eve_bases,
                run_seed=run_seed * 100 + condition_index,
            )

            for _, metric_key in METRICS:
                results[name][metric_key].append(measurement[metric_key])

            sifted_counts[name]["z"].append(measurement["z_sifted"])
            sifted_counts[name]["sample"].append(measurement["z_sample_size"])
            sifted_counts[name]["x"].append(measurement["x_sifted"])

            print(
                f"  {name:<17} "
                f"Z QBER={measurement['z_qber']:6.2f}% | "
                f"X QBER={measurement['x_qber']:6.2f}%"
            )

    print("\n" + "=" * 112)
    print("SUMMARY: MEAN ± POPULATION STANDARD DEVIATION")
    print("=" * 112)
    print(
        f"{'Condition':<17}"
        f"{'Z QBER':>17}"
        f"{'X QBER':>17}"
        f"{'Sample QBER':>19}"
        f"{'Z upper bound':>19}"
        f"{'Phase proxy':>18}"
    )
    print("-" * 107)

    for name, _, _, _ in EXPERIMENTS:
        values = results[name]
        z_mean, z_sd = mean_and_sd(values["z_qber"])
        x_mean, x_sd = mean_and_sd(values["x_qber"])
        sample_mean, sample_sd = mean_and_sd(values["z_sample_qber"])
        upper_mean, upper_sd = mean_and_sd(values["z_upper"])
        phase_mean, phase_sd = mean_and_sd(values["phase_upper"])

        print(
            f"{name:<17}"
            f"{z_mean:6.2f} ± {z_sd:5.2f}%"
            f"{x_mean:6.2f} ± {x_sd:5.2f}%"
            f"{sample_mean:7.2f} ± {sample_sd:5.2f}%"
            f"{upper_mean:7.2f} ± {upper_sd:5.2f}%"
            f"{phase_mean:6.2f} ± {phase_sd:5.2f}%"
        )

    print("\n" + "=" * 112)
    print("MEAN RAW-KEY CANDIDATE COUNTS AND EDUCATIONAL BUDGET")
    print("=" * 112)
    print(
        f"{'Condition':<17}"
        f"{'Z sifted mean':>16}"
        f"{'Sample mean':>15}"
        f"{'Remaining mean':>18}"
        f"{'Budget mean':>16}"
    )
    print("-" * 82)

    for name, _, _, _ in EXPERIMENTS:
        z_mean, _ = mean_and_sd(sifted_counts[name]["z"])
        sample_mean, _ = mean_and_sd(sifted_counts[name]["sample"])
        remaining_mean, _ = mean_and_sd(results[name]["z_remaining"])
        budget_mean, budget_sd = mean_and_sd(results[name]["budget"])

        print(
            f"{name:<17}"
            f"{z_mean:16.1f}"
            f"{sample_mean:15.1f}"
            f"{remaining_mean:18.1f}"
            f"{budget_mean:9.1f} ± {budget_sd:5.1f}"
        )

    print("\n" + "=" * 112)
    print("INTERPRETATION")
    print("=" * 112)
    print("1. Mean QBER summarises the average observed error rate across runs.")
    print("2. Standard deviation measures run-to-run variation.")
    print("3. Eve detection is supported if Eve conditions consistently show")
    print("   much higher QBER than ideal and noise-only conditions.")
    print("4. A 30% Z sample is used in every run for consistency with the")
    print("   preceding nested-sampling experiment.")
    print("5. The key budgets and phase-error proxies are educational only.")
    print("   They are not secure-key lengths or a composable BB84 proof.")
    print("\nEXPERIMENT COMPLETED.")


if __name__ == "__main__":
    main()
