import main_qkd
from finite_key_parameter_estimation import estimate_bb84_parameters
from finite_key_secret_key import calculate_educational_key_budget


# ==========================================================
# BB84 Z-BASIS SAMPLING EXPERIMENT
# ==========================================================
# Fixed transmission size: 10,000 qubits
# Z-basis sample fraction: 30%
# Conditions: Ideal, Noise only, Eve only, Eve + Noise
#
# Preserves the existing BB84 circuit, noise model,
# Eve intercept-resend implementation, and basis separation.
#
# IMPORTANT:
# The key-budget values are educational only. The current
# X-to-Z phase-error estimate is not a complete quantum
# security proof.


TRANSMISSION_SIZE = 10_000
Z_SAMPLE_FRACTION = 0.30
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
        main_qkd.BIT_FLIP_PROB
    )
]


def pct(value):
    return f"{value:.2f}%"


def run_experiment_set():
    # Override only the sampling fraction. All existing
    # BB84 functions and channel parameters remain unchanged.
    main_qkd.Z_SAMPLE_FRACTION = Z_SAMPLE_FRACTION

    print("=" * 104)
    print("BB84 Z-BASIS SAMPLING EXPERIMENT")
    print("=" * 104)
    print(f"Transmission size: {TRANSMISSION_SIZE:,} qubits")
    print(f"Z-basis sample fraction: {Z_SAMPLE_FRACTION:.0%}")
    print(f"Total epsilon: {TOTAL_EPSILON}")
    print("All four channel conditions use the same random bit/basis choices.")
    print("The quantum measurements are simulated separately per condition.")
    print("\nNo cryptographic key is generated or certified.")

    alice_bits = main_qkd.generate_random_bits(TRANSMISSION_SIZE)
    alice_bases = main_qkd.generate_random_bits(TRANSMISSION_SIZE)
    bob_bases = main_qkd.generate_random_bits(TRANSMISSION_SIZE)
    eve_bases = main_qkd.generate_random_bits(TRANSMISSION_SIZE)

    print("\n" + "-" * 104)
    print(
        f"{'Experiment':<18}"
        f"{'Z sifted':>10}"
        f"{'Z sample':>10}"
        f"{'Z errors':>10}"
        f"{'Z sample QBER':>15}"
        f"{'Z upper':>12}"
        f"{'X sifted':>10}"
        f"{'X QBER':>10}"
        f"{'Phase proxy':>14}"
        f"{'Budget':>12}"
    )
    print("-" * 121)

    results = []

    for name, eve, depol, flip in EXPERIMENTS:
        result = main_qkd.run_experiment(
            name,
            eve,
            depol,
            flip,
            alice_bits,
            alice_bases,
            bob_bases,
            eve_bases
        )

        z_sample = result["z_sample"]
        phase = result["phase_estimation"]

        if z_sample is None or phase is None:
            print(f"{name:<18} Insufficient data.")
            continue

        z_remaining = len(z_sample["alice_remaining"])

        estimates = estimate_bb84_parameters(
            z_sample_errors=z_sample["sample_errors"],
            z_sample_size=z_sample["sample_size"],
            z_remaining_size=z_remaining,
            x_test_errors=phase["x_errors"],
            x_test_size=phase["x_test_size"],
            epsilon_total=TOTAL_EPSILON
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
            finite_size_reserve_bits=ILLUSTRATIVE_RESERVE_BITS
        )

        results.append({
            "name": name,
            "z_sifted": result["z_length"],
            "z_sample_size": z_sample["sample_size"],
            "z_sample_errors": z_sample["sample_errors"],
            "z_sample_qber": z_sample["sample_qber"],
            "z_upper": z_upper,
            "z_remaining": z_remaining,
            "x_sifted": result["x_length"],
            "x_qber": result["x_qber"],
            "phase_upper_proxy": phase_upper,
            "budget": budget["estimated_budget_bits"],
            "x_errors": phase["x_errors"],
            "x_test_size": phase["x_test_size"]
        })

        budget_text = f'{budget["estimated_budget_bits"]} bits'

        print(
            f"{name:<18}"
            f'{result["z_length"]:>10}'
            f'{z_sample["sample_size"]:>10}'
            f'{z_sample["sample_errors"]:>10}'
            f'{pct(z_sample["sample_qber"]):>15}'
            f'{pct(z_upper):>12}'
            f'{result["x_length"]:>10}'
            f'{pct(result["x_qber"]):>10}'
            f'{pct(phase_upper):>14}'
            f'{budget_text:>12}'
        )

    print("\n" + "=" * 104)
    print("DETAILED RESULTS")
    print("=" * 104)

    for item in results:
        print(f"\n{item['name']}")
        print(f"  Z sifted bits: {item['z_sifted']}")
        print(
            f"  Z sample: {item['z_sample_errors']} errors / "
            f"{item['z_sample_size']} bits "
            f"({item['z_sample_qber']:.2f}%)"
        )
        print(f"  Z remaining bits: {item['z_remaining']}")
        print(f"  Z remaining bit-error upper bound: {item['z_upper']:.2f}%")
        print(
            f"  X test: {item['x_errors']} errors / "
            f"{item['x_test_size']} bits"
        )
        print(f"  X observed QBER: {item['x_qber']:.2f}%")
        print(
            "  X-derived phase-error proxy upper bound: "
            f"{item['phase_upper_proxy']:.2f}%"
        )
        print(f"  Educational key budget: {item['budget']} bits")

    print("\n" + "=" * 104)
    print("EXPERIMENT COMPLETED")
    print("Compare this run with the previous 20% Z-sample experiment.")
    print("Larger Z samples sacrifice more raw key bits but can tighten")
    print("the classical Z-bit-error sampling bound.")
    print("The phase-error proxy and key budgets are not security-certified.")
    print("=" * 104)


if __name__ == "__main__":
    run_experiment_set()
