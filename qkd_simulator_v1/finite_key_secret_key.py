import math


# ==========================================================
# EDUCATIONAL BB84 FINITE-KEY BUDGET MODEL
# ==========================================================
#
# Combines:
#   - Z-basis remaining-bit error upper bound
#   - X-basis phase-error proxy
#   - Approximate error-correction leakage
#   - An explicitly illustrative finite-size reserve
#
# IMPORTANT:
# This is NOT a composable finite-key BB84 security proof.
# The X-to-Z phase-error conversion in the preceding
# educational module is not a rigorous quantum-security
# bound. Do not use this model to generate or certify keys.


def binary_entropy(p):
    """Binary entropy h2(p), in bits."""
    if not 0 <= p <= 1:
        raise ValueError("Probability must be between 0 and 1.")

    if p in (0, 1):
        return 0.0

    return -p * math.log2(p) - (1 - p) * math.log2(1 - p)


def calculate_educational_key_budget(
    remaining_z_bits,
    z_bit_error_upper_percent,
    phase_error_upper_percent,
    error_correction_efficiency=1.16,
    finite_size_reserve_bits=60
):
    """
    Educational key-budget estimate.

    Approximate model:
      privacy term = n * [1 - h2(phase_error_upper)]
      EC leakage   = f_EC * n * h2(bit_error_upper)
      budget       = privacy term - EC leakage - reserve

    This is a teaching calculation only, not a security theorem.
    """

    if type(remaining_z_bits) is not int or remaining_z_bits <= 0:
        raise ValueError("Remaining Z bits must be positive.")

    if not 0 <= z_bit_error_upper_percent <= 100:
        raise ValueError("Bit-error upper bound must be 0 to 100 percent.")

    if not 0 <= phase_error_upper_percent <= 100:
        raise ValueError("Phase-error upper bound must be 0 to 100 percent.")

    if not math.isfinite(error_correction_efficiency) or error_correction_efficiency < 1:
        raise ValueError("Error-correction efficiency must be at least 1.")

    if type(finite_size_reserve_bits) is not int or finite_size_reserve_bits < 0:
        raise ValueError("Finite-size reserve cannot be negative.")

    q_bit = z_bit_error_upper_percent / 100
    q_phase = phase_error_upper_percent / 100

    # Maximise entropy over the whole admissible interval [0, upper].
    h_bit = binary_entropy(min(q_bit, 0.5))
    h_phase = binary_entropy(min(q_phase, 0.5))

    privacy_term = math.floor(
        remaining_z_bits * (1 - h_phase)
    )

    leakage_ec = math.ceil(
        error_correction_efficiency
        * remaining_z_bits
        * h_bit
    )

    final_budget = (
        privacy_term
        - leakage_ec
        - finite_size_reserve_bits
    )

    return {
        "remaining_z_bits": remaining_z_bits,
        "z_bit_error_upper_percent": z_bit_error_upper_percent,
        "phase_error_upper_percent": phase_error_upper_percent,
        "bit_entropy": h_bit,
        "phase_entropy": h_phase,
        "privacy_term_bits": privacy_term,
        "error_correction_leakage_bits": leakage_ec,
        "finite_size_reserve_bits": finite_size_reserve_bits,
        "estimated_budget_bits": final_budget,
        "positive_budget": final_budget > 0
    }


def display_result(title, result):
    print("\n" + "=" * 66)
    print(title)
    print("=" * 66)
    print("Remaining Z bits:", result["remaining_z_bits"])
    print(
        "Z bit-error upper bound:",
        f'{result["z_bit_error_upper_percent"]:.2f}%'
    )
    print(
        "Phase-error upper proxy:",
        f'{result["phase_error_upper_percent"]:.2f}%'
    )
    print("Binary entropy of bit error:", f'{result["bit_entropy"]:.4f}')
    print("Binary entropy of phase error:", f'{result["phase_entropy"]:.4f}')
    print("Privacy term:", result["privacy_term_bits"], "bits")
    print(
        "Approximate error-correction leakage:",
        result["error_correction_leakage_bits"],
        "bits"
    )
    print(
        "Illustrative finite-size reserve:",
        result["finite_size_reserve_bits"],
        "bits"
    )
    print("Estimated key budget:", result["estimated_budget_bits"], "bits")

    if result["positive_budget"]:
        print("MODEL OUTPUT: Positive educational budget.")
    else:
        print("MODEL OUTPUT: No positive educational budget.")


if __name__ == "__main__":

    print("=" * 66)
    print("BB84 EDUCATIONAL FINITE-KEY BUDGET ESTIMATION")
    print("=" * 66)
    print("Demonstration inputs from the previous parameter-estimation run:")
    print("Remaining Z bits: 1,080")
    print("Z error upper bound: 27.69%")
    print("X-derived phase-error proxy: 11.48%")
    print("Error-correction efficiency: 1.16")
    print("Illustrative reserve: 60 bits")

    result = calculate_educational_key_budget(
        remaining_z_bits=1080,
        z_bit_error_upper_percent=27.69,
        phase_error_upper_percent=11.48,
        error_correction_efficiency=1.16,
        finite_size_reserve_bits=60
    )

    display_result("COMBINED EDUCATIONAL KEY-BUDGET RESULT", result)

    print("\n" + "=" * 66)
    print("CALCULATION COMPLETED")
    print("This result is not a certified secret-key length.")
    print("A rigorous BB84 proof and protocol-specific bounds are required.")
    print("=" * 66)
