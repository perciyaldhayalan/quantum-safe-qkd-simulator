
import math


def estimate_phase_error(
    x_alice,
    x_bob,
    z_key_length,
    epsilon=0.000001
):
    """
    Educational phase-error estimation using a
    Serfling-style random-sampling bound.

    Assumption:
    X-basis test errors are treated as a random
    sample of a conceptual population containing
    the X test positions and Z-key phase-error positions.

    This is not a complete finite-key BB84 security proof.
    """

    if len(x_alice) != len(x_bob):
        raise ValueError("X-basis key lengths must match.")

    if not x_alice:
        raise ValueError("X-basis test data cannot be empty.")

    if z_key_length < 1:
        raise ValueError("Z-basis key length must be positive.")

    if not 0 < epsilon < 1:
        raise ValueError("Epsilon must be between 0 and 1.")

    if any(bit not in (0, 1) for bit in x_alice + x_bob):
        raise ValueError("Keys must contain only binary bits.")

    # --------------------------------------
    # STEP 1: OBSERVED X-BASIS ERRORS
    # --------------------------------------

    sample_size = len(x_alice)

    observed_errors = sum(
        a != b for a, b in zip(x_alice, x_bob)
    )

    observed_phase_error = observed_errors / sample_size

    # --------------------------------------
    # STEP 2: SERFLING-STYLE BOUND
    # --------------------------------------

    population_size = sample_size + z_key_length

    deviation = math.sqrt(
        (
            population_size - sample_size + 1
        ) / (
            2 * sample_size * population_size
        )
        * math.log(1 / epsilon)
    )

    # Bound the error rate in the unsampled
    # Z-key portion using the population bound.
    population_upper = min(
        1.0,
        observed_phase_error + deviation
    )

    remaining_upper = min(
        1.0,
        (
            population_size * population_upper
            - sample_size * observed_phase_error
        ) / z_key_length
    )

    # Conservative integer error count.
    phase_errors_upper = math.ceil(
        z_key_length * remaining_upper
    )

    phase_errors_upper = min(
        z_key_length,
        phase_errors_upper
    )

    phase_error_upper_percent = (
        phase_errors_upper / z_key_length
    ) * 100

    return {
        "x_sample_size": sample_size,
        "observed_errors": observed_errors,
        "observed_phase_error": observed_phase_error * 100,
        "z_key_length": z_key_length,
        "epsilon": epsilon,
        "deviation": deviation,
        "phase_errors_upper": phase_errors_upper,
        "phase_error_upper": phase_error_upper_percent
    }


# ==========================================
# STANDALONE TEST
# ==========================================

if __name__ == "__main__":

    # Example X-basis test data.
    x_alice = [
        0, 1, 1, 0, 1, 0, 1, 0, 1, 1,
        0, 1, 0, 1, 1, 0, 0, 1, 0, 1
    ]

    x_bob = x_alice.copy()

    # Introduce two artificial errors.
    x_bob[3] ^= 1
    x_bob[12] ^= 1

    z_key_length = 200

    result = estimate_phase_error(
        x_alice,
        x_bob,
        z_key_length,
        epsilon=0.000001
    )

    print("====== BB84 PHASE ERROR ESTIMATION ======")

    print("X-basis sample size:", result["x_sample_size"])

    print("Observed X-basis errors:", result["observed_errors"])

    print(
        "Observed X-basis error rate:",
        f"{result['observed_phase_error']:.2f}%"
    )

    print("\n====== STATISTICAL UPPER BOUND ======")

    print("Z-basis key length:", result["z_key_length"])

    print("Epsilon:", result["epsilon"])

    print(
        "Estimated maximum phase errors:",
        result["phase_errors_upper"]
    )

    print(
        "Upper phase-error rate:",
        f"{result['phase_error_upper']:.2f}%"
    )

    print("\nPHASE ERROR ESTIMATION COMPLETED")
