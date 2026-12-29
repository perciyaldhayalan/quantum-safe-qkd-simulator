
import secrets
import math


def parameter_estimation(
    alice_key,
    bob_key,
    sample_fraction=0.20,
    epsilon=0.000001
):
    """
    Random sampling without replacement.

    Calculates:
    1. Observed sample QBER.
    2. A conservative upper confidence bound
       for the total population QBER.
    3. A conservative upper bound for the
       remaining key's error rate.

    This is a statistical demonstration, not
    a complete finite-key BB84 security proof.
    """

    if len(alice_key) != len(bob_key):
        raise ValueError("Alice and Bob keys must have equal lengths.")

    if len(alice_key) < 2:
        raise ValueError("At least two sifted bits are required.")

    if not 0 < sample_fraction < 1:
        raise ValueError("Sample fraction must be between 0 and 1.")

    if not 0 < epsilon < 1:
        raise ValueError("Epsilon must be between 0 and 1.")

    if any(bit not in (0, 1) for bit in alice_key + bob_key):
        raise ValueError("Keys must contain only binary bits.")

    total_length = len(alice_key)

    sample_size = int(total_length * sample_fraction)
    sample_size = max(1, min(sample_size, total_length - 1))

    # Random sampling without replacement.
    rng = secrets.SystemRandom()

    sample_positions = set(
        rng.sample(range(total_length), sample_size)
    )

    alice_test = []
    bob_test = []

    alice_remaining = []
    bob_remaining = []

    for i in range(total_length):

        if i in sample_positions:
            alice_test.append(alice_key[i])
            bob_test.append(bob_key[i])

        else:
            alice_remaining.append(alice_key[i])
            bob_remaining.append(bob_key[i])

    # Calculate observed sample errors.
    sample_errors = sum(
        a != b for a, b in zip(alice_test, bob_test)
    )

    sample_qber = sample_errors / sample_size

    # --------------------------------------
    # SERFLING UPPER CONFIDENCE BOUND
    # --------------------------------------

    # One-sided Serfling sampling bound:
    # P(sample mean - population mean >= t)
    # <= exp(-2*n*t^2*N/(N-n+1))

    deviation = math.sqrt(
        (
            (total_length - sample_size + 1)
            / (2 * sample_size * total_length)
        )
        * math.log(1 / epsilon)
    )

    population_qber_upper = min(
        1.0,
        sample_qber + deviation
    )

    # Convert the population bound into a
    # conservative integer bound on total errors.
    total_errors_upper = math.ceil(
        total_length * population_qber_upper
    )

    total_errors_upper = min(
        total_length,
        total_errors_upper
    )

    # The sampled errors are already known.
    remaining_errors_upper = max(
        0,
        total_errors_upper - sample_errors
    )

    remaining_length = total_length - sample_size

    remaining_errors_upper = min(
        remaining_length,
        remaining_errors_upper
    )

    remaining_qber_upper = (
        remaining_errors_upper / remaining_length
    )

    return {
        "total_length": total_length,
        "sample_size": sample_size,
        "sample_errors": sample_errors,
        "sample_qber": sample_qber * 100,
        "epsilon": epsilon,
        "population_qber_upper": population_qber_upper * 100,
        "remaining_length": remaining_length,
        "remaining_errors_upper": remaining_errors_upper,
        "remaining_qber_upper": remaining_qber_upper * 100,
        "alice_remaining": alice_remaining,
        "bob_remaining": bob_remaining
    }


# ==========================================
# STANDALONE TEST
# ==========================================

if __name__ == "__main__":

    import random

    random.seed(42)

    KEY_LENGTH = 500

    alice_key = [
        random.randint(0, 1)
        for _ in range(KEY_LENGTH)
    ]

    bob_key = alice_key.copy()

    # Introduce artificial channel errors.
    for i in range(KEY_LENGTH):

        if random.random() < 0.02:
            bob_key[i] ^= 1

    actual_errors = sum(
        a != b for a, b in zip(alice_key, bob_key)
    )

    actual_qber = actual_errors / KEY_LENGTH * 100

    result = parameter_estimation(
        alice_key,
        bob_key,
        sample_fraction=0.20,
        epsilon=0.000001
    )

    print("====== BB84 PARAMETER ESTIMATION ======")

    print("Original sifted key:", result["total_length"])

    print("Test sample size:", result["sample_size"])

    print("Remaining key length:", result["remaining_length"])

    print("Sample errors:", result["sample_errors"])

    print(f"Sample QBER: {result['sample_qber']:.2f}%")

    print("\n====== STATISTICAL CONFIDENCE BOUND ======")

    print(f"Actual simulated QBER: {actual_qber:.2f}%")

    print(
        "Population QBER upper bound:",
        f"{result['population_qber_upper']:.2f}%"
    )

    print(
        "Remaining-key QBER upper bound:",
        f"{result['remaining_qber_upper']:.2f}%"
    )

    print(
        "Maximum estimated remaining errors:",
        result["remaining_errors_upper"]
    )

    print("Epsilon:", result["epsilon"])

    print("\nSampled bits sacrificed:", result["sample_size"])

    print("Remaining bits reserved for reconciliation.")

    print("\nPARAMETER ESTIMATION COMPLETED")
