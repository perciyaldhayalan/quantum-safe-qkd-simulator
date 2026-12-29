import main_qkd
from secret_key_estimation import estimate_key_budget


# ==========================================
# BB84 SCALING EXPERIMENT
# ==========================================
# Tests 1,000, 5,000 and 10,000 transmitted qubits.
# Requires main_qkd.py and secret_key_estimation.py
# in the same project folder.
#
# This is an educational simulation, not a
# composable finite-key security proof.


TRANSMISSION_SIZES = [1000, 5000, 10000]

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
    return "N/A" if value is None else f"{value:.2f}%"


def run_scaling_experiment(n):
    print("\n" + "#" * 76)
    print(f"TRANSMISSION SIZE: {n:,} QUBITS")
    print("#" * 76)

    # Generate one shared set of random choices for the four
    # channel conditions at this transmission size.
    alice_bits = main_qkd.generate_random_bits(n)
    alice_bases = main_qkd.generate_random_bits(n)
    bob_bases = main_qkd.generate_random_bits(n)
    eve_bases = main_qkd.generate_random_bits(n)

    print(
        f"{'Experiment':<18}"
        f"{'Z bits':>9}"
        f"{'X bits':>9}"
        f"{'Z sample QBER':>16}"
        f"{'X QBER':>12}"
        f"{'Phase upper':>14}"
        f"{'Key budget':>13}"
    )
    print("-" * 91)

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

        sample = result["z_sample"]
        phase = result["phase_estimation"]

        if sample is None or phase is None:
            sample_qber = None
            phase_upper = None
            key_budget = None
        else:
            sample_qber = sample["sample_qber"]
            phase_upper = phase["phase_error_upper"]

            budget = estimate_key_budget(
                z_key_length=len(sample["alice_remaining"]),
                z_sample_errors=sample["sample_errors"],
                z_sample_size=sample["sample_size"],
                phase_error_upper_percent=phase_upper,
                error_correction_efficiency=1.16,
                finite_size_reserve_bits=60
            )
            key_budget = budget["estimated_final_budget_bits"]

        budget_text = "N/A" if key_budget is None else f"{key_budget} bits"

        print(
            f"{name:<18}"
            f"{result['z_length']:>9}"
            f"{result['x_length']:>9}"
            f"{pct(sample_qber):>16}"
            f"{pct(result['x_qber']):>12}"
            f"{pct(phase_upper):>14}"
            f"{budget_text:>13}"
        )


def main():
    print("=" * 76)
    print("BB84 TRANSMISSION-SIZE SCALING EXPERIMENT")
    print("=" * 76)
    print("Sizes:", ", ".join(f"{n:,}" for n in TRANSMISSION_SIZES))
    print("Four channel conditions will be tested at each size.")
    print("Allow the simulation to finish; 10,000 qubits takes longer.")
    print("\nAll key-budget values are illustrative only.")

    for n in TRANSMISSION_SIZES:
        run_scaling_experiment(n)

    print("\n" + "=" * 76)
    print("SCALING EXPERIMENT COMPLETED")
    print("No cryptographic key has been generated or certified.")
    print("=" * 76)


if __name__ == "__main__":
    main()
