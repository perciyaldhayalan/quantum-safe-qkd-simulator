import math


# ==========================================
# EDUCATIONAL BB84 SECRET-KEY BUDGET ESTIMATOR
# ==========================================
#
# IMPORTANT:
# This is a learning model, NOT a composable
# finite-key security proof and NOT suitable
# for generating real cryptographic keys.
#
# It illustrates the key-budget relationship:
#
# key budget = n * [1 - h2(e_phase)]
#              - error-correction leakage
#              - illustrative finite-size reserve
#
# The Z-basis sample QBER below is only a point
# estimate. A rigorous implementation must use a
# valid confidence bound for bit errors too.


def binary_entropy(error_rate):
    """Calculate binary entropy h2(p), with p between 0 and 1."""
    if not 0 <= error_rate <= 1:
        raise ValueError("Error rate must be between 0 and 1.")

    if error_rate == 0 or error_rate == 1:
        return 0.0

    return (
        -error_rate * math.log2(error_rate)
        -(1 - error_rate) * math.log2(1 - error_rate)
    )


def estimate_key_budget(
    z_key_length,
    z_sample_errors,
    z_sample_size,
    phase_error_upper_percent,
    error_correction_efficiency=1.16,
    finite_size_reserve_bits=60
):
    """
    Return an educational estimate of the remaining
    secret-key budget.

    The finite-size reserve is a configurable teaching
    allowance, not a security theorem or a proven bound.
    """

    if z_key_length <= 0:
        raise ValueError("Z key length must be positive.")

    if z_sample_size <= 0:
        raise ValueError("Z sample size must be positive.")

    if not 0 <= z_sample_errors <= z_sample_size:
        raise ValueError("Invalid number of Z sample errors.")

    if not 0 <= phase_error_upper_percent <= 100:
        raise ValueError("Phase-error percentage must be 0 to 100.")

    if error_correction_efficiency < 1:
        raise ValueError("Error-correction efficiency should be at least 1.")

    if finite_size_reserve_bits < 0:
        raise ValueError("Finite-size reserve cannot be negative.")

    # Point estimate from the revealed Z-basis sample.
    bit_error_rate = z_sample_errors / z_sample_size

    # Upper bound supplied by the phase-error estimator.
    phase_error_rate = phase_error_upper_percent / 100

    h_bit = binary_entropy(bit_error_rate)
    h_phase = binary_entropy(phase_error_rate)

    # Approximate information revealed during error correction.
    leakage_ec = math.ceil(
        error_correction_efficiency
        * z_key_length
        * h_bit
    )

    # Educational privacy-amplification budget.
    privacy_budget = math.floor(
        z_key_length * (1 - h_phase)
    )

    estimated_final_budget = (
        privacy_budget
        - leakage_ec
        - finite_size_reserve_bits
    )

    return {
        "z_key_length": z_key_length,
        "z_sample_qber_percent": bit_error_rate * 100,
        "phase_error_upper_percent": phase_error_upper_percent,
        "binary_entropy_bit": h_bit,
        "binary_entropy_phase": h_phase,
        "privacy_budget_bits": privacy_budget,
        "error_correction_leakage_bits": leakage_ec,
        "finite_size_reserve_bits": finite_size_reserve_bits,
        "estimated_final_budget_bits": estimated_final_budget,
        "positive_budget": estimated_final_budget > 0
    }


def print_result(name, result):
    print("\n" + "=" * 58)
    print(name)
    print("=" * 58)
    print("Remaining Z-key bits:", result["z_key_length"])
    print("Z sample QBER:", f'{result["z_sample_qber_percent"]:.2f}%')
    print(
        "Upper phase-error rate:",
        f'{result["phase_error_upper_percent"]:.2f}%'
    )
    print(
        "Binary entropy of bit error:",
        f'{result["binary_entropy_bit"]:.4f}'
    )
    print(
        "Binary entropy of phase error:",
        f'{result["binary_entropy_phase"]:.4f}'
    )
    print("Privacy budget:", result["privacy_budget_bits"], "bits")
    print(
        "Estimated error-correction leakage:",
        result["error_correction_leakage_bits"],
        "bits"
    )
    print(
        "Illustrative finite-size reserve:",
        result["finite_size_reserve_bits"],
        "bits"
    )
    print(
        "Estimated final key budget:",
        result["estimated_final_budget_bits"],
        "bits"
    )

    if result["positive_budget"]:
        print("MODEL RESULT: Positive educational key budget.")
    else:
        print("MODEL RESULT: No positive key budget in this example.")


if __name__ == "__main__":

    print("BB84 EDUCATIONAL SECRET-KEY BUDGET ESTIMATION")
    print("These values are from the latest example run.")
    print("This model does NOT certify a secure key.")

    # Latest run values:
    # Remaining Z bits = 216
    # Z sample size = 54
    # Phase bounds = 24.54%, 25.93%, 49.54%, 49.54%

    experiments = [
        {
            "name": "A - Ideal",
            "z_key_length": 216,
            "z_sample_errors": 0,
            "z_sample_size": 54,
            "phase_error_upper_percent": 24.54
        },
        {
            "name": "B - Noise only",
            "z_key_length": 216,
            "z_sample_errors": 0,
            "z_sample_size": 54,
            "phase_error_upper_percent": 25.93
        },
        {
            "name": "C - Eve only",
            "z_key_length": 216,
            "z_sample_errors": 17,
            "z_sample_size": 54,
            "phase_error_upper_percent": 49.54
        },
        {
            "name": "D - Eve + Noise",
            "z_key_length": 216,
            "z_sample_errors": 8,
            "z_sample_size": 54,
            "phase_error_upper_percent": 49.54
        }
    ]

    for experiment in experiments:
        name = experiment.pop("name")
        result = estimate_key_budget(**experiment)
        print_result(name, result)

    print("\n" + "=" * 58)
    print("ESTIMATION COMPLETED")
    print("Reminder: educational model only; no secure key generated.")
