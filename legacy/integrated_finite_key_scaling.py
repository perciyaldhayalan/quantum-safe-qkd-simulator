import main_qkd
from finite_key_parameter_estimation import estimate_bb84_parameters
from finite_key_secret_key import calculate_educational_key_budget


# ==========================================================
# INTEGRATED BB84 FINITE-SAMPLE SCALING STUDY
# ==========================================================
#
# Runs 1,000 / 5,000 / 10,000 transmitted qubits through:
#   A. Ideal channel
#   B. Noise only
#   C. Eve only
#   D. Eve + noise
#
# For each run:
#   1. Main BB84 simulator produces Z and X sifted data.
#   2. A random Z sample is revealed for bit-error estimation.
#   3. The X test errors are used for an educational phase-error
#      proxy via the current finite-sample module.
#   4. Both bounds are passed to the educational key-budget model.
#
# IMPORTANT:
# This is an educational integration, not a complete,
# composable finite-key BB84 security proof. In particular,
# the X-to-Z phase-error step is only a proxy here.


TRANSMISSION_SIZES = [1000, 5000, 10000]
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


def run_one_size(n):
    print("\n" + "#" * 100)
    print(f"TRANSMISSION SIZE: {n:,} QUBITS")
    print("#" * 100)

    alice_bits = main_qkd.generate_random_bits(n)
    alice_bases = main_qkd.generate_random_bits(n)
    bob_bases = main_qkd.generate_random_bits(n)
    eve_bases = main_qkd.generate_random_bits(n)

    print(
        f"{'Experiment':<18}"
        f"{'Z remain':>11}"
        f"{'Z sample':>10}"
        f"{'Z errors':>10}"
        f"{'Z upper':>11}"
        f"{'X tests':>10}"
        f"{'X errors':>10}"
        f"{'Phase proxy':>13}"
        f"{'Budget':>12}"
    )
    print("-" * 105)

    for name, eve, depol, flip in EXPERIMENTS:
        experiment = main_qkd.run_experiment(
            name,
            eve,
            depol,
            flip,
            alice_bits,
            alice_bases,
            bob_bases,
            eve_bases
        )

        z_sample = experiment["z_sample"]
        x_alice = experiment["x_alice"] if "x_alice" in experiment else None
        x_bob = experiment["x_bob"] if "x_bob" in experiment else None

        # Current main_qkd.run_experiment returns X-basis lengths and
        # phase_estimation, but not raw X vectors. Reconstructing the
        # raw X vectors is not possible from its return object.
        # The existing phase_estimation result contains observed X
        # sample size and errors, so use those exact measured values.
        phase = experiment.get("phase_estimation")

        if z_sample is None or phase is None:
            print(f"{name:<18} Insufficient data for estimates.")
            continue

        z_remaining = len(z_sample["alice_remaining"])
        x_test_size = phase["x_test_size"]
        x_test_errors = phase["x_errors"]

        estimates = estimate_bb84_parameters(
            z_sample_errors=z_sample["sample_errors"],
            z_sample_size=z_sample["sample_size"],
            z_remaining_size=z_remaining,
            x_test_errors=x_test_errors,
            x_test_size=x_test_size,
            epsilon_total=TOTAL_EPSILON
        )

        z_upper = (
            estimates["z_bit_error_bound"]["remaining_error_rate_upper"]
            * 100
        )
        phase_upper = (
            estimates["x_phase_error_proxy"]["remaining_error_rate_upper"]
            * 100
        )

        budget = calculate_educational_key_budget(
            remaining_z_bits=z_remaining,
            z_bit_error_upper_percent=z_upper,
            phase_error_upper_percent=phase_upper,
            error_correction_efficiency=ERROR_CORRECTION_EFFICIENCY,
            finite_size_reserve_bits=ILLUSTRATIVE_RESERVE_BITS
        )

        budget_text = f'{budget["estimated_budget_bits"]} bits'

        print(
            f"{name:<18}"
            f"{z_remaining:>11}"
            f'{z_sample["sample_size"]:>10}'
            f'{z_sample["sample_errors"]:>10}'
            f'{pct(z_upper):>11}'
            f'{x_test_size:>10}'
            f'{x_test_errors:>10}'
            f'{pct(phase_upper):>13}'
            f'{budget_text:>12}'
        )

        print(
            f"  {name}: Z observed={z_sample['sample_qber']:.2f}%, "
            f"X observed={phase['observed_x_qber']:.2f}%, "
            f"Z upper={z_upper:.2f}%, phase proxy upper={phase_upper:.2f}%."
        )

    print("\nNote: all key budgets are educational model outputs only.")


def main():
    print("=" * 100)
    print("INTEGRATED BB84 FINITE-SAMPLE SCALING STUDY")
    print("=" * 100)
    print("Transmission sizes:", ", ".join(f"{n:,}" for n in TRANSMISSION_SIZES))
    print("Total epsilon:", TOTAL_EPSILON)
    print("Epsilon is split between Z and X estimates by the parameter module.")
    print("This may take several minutes at 10,000 qubits.")
    print("\nNo cryptographic key is generated or certified.")

    for n in TRANSMISSION_SIZES:
        run_one_size(n)

    print("\n" + "=" * 100)
    print("INTEGRATED SCALING STUDY COMPLETED")
    print("The phase-error estimate remains an educational proxy.")
    print("Do not interpret positive model budgets as secure key lengths.")
    print("=" * 100)


if __name__ == "__main__":
    main()
