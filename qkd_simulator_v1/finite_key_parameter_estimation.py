import math


# ==========================================================
# EDUCATIONAL FINITE-SAMPLE PARAMETER ESTIMATION
# ==========================================================
#
# This module calculates Serfling-style upper confidence
# bounds for a sample drawn without replacement from a
# classical binary population.
#
# Z-basis:
#   A revealed Z sample estimates bit errors in the
#   unrevealed Z-key positions.
#
# X-basis:
#   The X-basis test error is reported as a phase-error
#   proxy for the Z key. A real BB84 security proof must
#   derive this using a valid quantum sampling / uncertainty
#   argument and the protocol's exact assumptions.
#
# THIS MODULE IS EDUCATIONAL. IT IS NOT A COMPLETE,
# COMPOSABLE, FINITE-KEY BB84 SECURITY PROOF.


def serfling_remaining_error_bound(
    sample_errors,
    sample_size,
    remaining_size,
    epsilon
):
    """
    Bound the error fraction in the unobserved part of a
    finite binary population, from a sample drawn uniformly
    without replacement.

    Returns a conservative upper bound on the number and
    fraction of errors in the remaining population.
    """

    if any(type(x) is not int for x in (sample_size, remaining_size, sample_errors)):
        raise ValueError("Counts must be integers.")
    if sample_size <= 0:
        raise ValueError("Sample size must be positive.")

    if remaining_size <= 0:
        raise ValueError("Remaining size must be positive.")

    if not 0 <= sample_errors <= sample_size:
        raise ValueError("Sample errors must be between 0 and sample size.")

    if not 0 < epsilon < 1:
        raise ValueError("Epsilon must be between 0 and 1.")

    population_size = sample_size + remaining_size
    observed_rate = sample_errors / sample_size

    # Serfling deviation for sampling without replacement.
    deviation = math.sqrt(
        (
            population_size - sample_size + 1
        ) / (
            2 * sample_size * population_size
        )
        * (-math.log(epsilon))
    )

    population_rate_upper = min(1.0, observed_rate + deviation)

    # Convert the bound on the full population into a bound
    # on the unseen/remaining part.
    remaining_rate_upper = min(
        1.0,
        (
            population_size * population_rate_upper
            - sample_size * observed_rate
        ) / remaining_size
    )

    remaining_errors_upper = min(
        remaining_size,
        math.ceil(remaining_size * remaining_rate_upper)
    )

    return {
        "sample_size": sample_size,
        "sample_errors": sample_errors,
        "observed_error_rate": observed_rate,
        "remaining_size": remaining_size,
        "deviation": deviation,
        "epsilon": epsilon,
        "remaining_error_rate_upper": (
            remaining_errors_upper / remaining_size
        ),
        "remaining_errors_upper": remaining_errors_upper
    }


def estimate_bb84_parameters(
    z_sample_errors,
    z_sample_size,
    z_remaining_size,
    x_test_errors,
    x_test_size,
    epsilon_total=1e-6
):
    """
    Estimate:
      1. Z-key bit-error upper bound from the revealed Z sample.
      2. X-test-derived phase-error proxy for the remaining Z key.

    The total failure budget is split equally between the two
    estimates using a union-bound allocation.
    """

    if not 0 < epsilon_total < 1:
        raise ValueError("Total epsilon must be between 0 and 1.")

    epsilon_each = epsilon_total / 2

    z_bound = serfling_remaining_error_bound(
        sample_errors=z_sample_errors,
        sample_size=z_sample_size,
        remaining_size=z_remaining_size,
        epsilon=epsilon_each
    )

    x_bound = serfling_remaining_error_bound(
        sample_errors=x_test_errors,
        sample_size=x_test_size,
        remaining_size=z_remaining_size,
        epsilon=epsilon_each
    )

    return {
        "epsilon_total": epsilon_total,
        "epsilon_each": epsilon_each,
        "z_bit_error_bound": z_bound,
        "x_phase_error_proxy": x_bound
    }


def print_bound(title, result):
    print("\n" + title)
    print("-" * 58)
    print("Sample size:", result["sample_size"])
    print("Observed sample errors:", result["sample_errors"])
    print(
        "Observed sample error rate:",
        f'{result["observed_error_rate"] * 100:.2f}%'
    )
    print("Remaining key bits:", result["remaining_size"])
    print(
        "Upper bound on remaining errors:",
        result["remaining_errors_upper"]
    )
    print(
        "Upper bound on remaining error rate:",
        f'{result["remaining_error_rate_upper"] * 100:.2f}%'
    )
    print("Allocated epsilon:", result["epsilon"])


if __name__ == "__main__":

    print("=" * 64)
    print("BB84 EDUCATIONAL FINITE-SAMPLE PARAMETER ESTIMATION")
    print("=" * 64)

    # Example values from the latest 10,000-qubit scaling run
    # are not used here because the Z/X sample counts vary
    # randomly. This is a clearly labelled demonstration case.
    z_sample_errors = 2
    z_sample_size = 120
    z_remaining_size = 1080

    x_test_errors = 3
    x_test_size = 1250

    result = estimate_bb84_parameters(
        z_sample_errors=z_sample_errors,
        z_sample_size=z_sample_size,
        z_remaining_size=z_remaining_size,
        x_test_errors=x_test_errors,
        x_test_size=x_test_size,
        epsilon_total=1e-6
    )

    print("Total failure-probability budget:", result["epsilon_total"])
    print("Epsilon allocated to each estimate:", result["epsilon_each"])

    print_bound(
        "Z-BASIS BIT-ERROR CONFIDENCE BOUND",
        result["z_bit_error_bound"]
    )

    print_bound(
        "X-BASIS PHASE-ERROR PROXY",
        result["x_phase_error_proxy"]
    )

    print("\n" + "=" * 64)
    print("ESTIMATION COMPLETED")
    print("The X-to-Z phase-error step is illustrative, not a")
    print("complete quantum-security proof.")
    print("=" * 64)
