
import random


def calculate_parity(bits):
    return sum(bits) % 2


def block_parity(alice, bob, positions):
    alice_parity = calculate_parity([alice[i] for i in positions])
    bob_parity = calculate_parity([bob[i] for i in positions])

    return alice_parity, bob_parity


def locate_error(alice, bob, positions, parity_checks):
    """
    Locate one error in a block using binary parity search.
    """

    start = 0
    end = len(positions) - 1

    while start < end:

        mid = (start + end) // 2
        left_positions = positions[start:mid + 1]

        alice_parity, bob_parity = block_parity(
            alice, bob, left_positions
        )

        parity_checks[0] += 1

        if alice_parity != bob_parity:
            end = mid
        else:
            start = mid + 1

    return positions[start]


def reconcile(alice, bob, block_size=8, passes=6, seed=42):

    if len(alice) != len(bob):
        raise ValueError("Alice and Bob keys must have equal lengths.")

    if block_size < 1 or passes < 1:
        raise ValueError("Block size and passes must be positive.")

    corrected_bob = bob.copy()

    corrections = 0
    parity_checks = [0]

    # Each pass uses a new random permutation.
    rng = random.Random(seed)

    previous_blocks = []

    for pass_number in range(passes):

        current_block_size = block_size * (2 ** pass_number)

        positions = list(range(len(alice)))
        rng.shuffle(positions)

        current_blocks = []

        corrected_positions = set()

        # ----------------------------------
        # CURRENT PASS
        # ----------------------------------

        for start in range(0, len(positions), current_block_size):

            block = positions[start:start + current_block_size]

            current_blocks.append(block)

            alice_parity, bob_parity = block_parity(
                alice, corrected_bob, block
            )

            parity_checks[0] += 1

            while alice_parity != bob_parity:

                error_position = locate_error(
                    alice,
                    corrected_bob,
                    block,
                    parity_checks
                )

                corrected_bob[error_position] ^= 1

                corrections += 1
                corrected_positions.add(error_position)

                # Recheck this block after correction.
                alice_parity, bob_parity = block_parity(
                    alice, corrected_bob, block
                )

                parity_checks[0] += 1

        # ----------------------------------
        # SELECTIVE BACKTRACKING
        # ----------------------------------

        # Only revisit previous blocks containing
        # positions corrected in the current pass.

        for old_pass_blocks in previous_blocks:

            for old_block in old_pass_blocks:

                if not corrected_positions.intersection(old_block):
                    continue

                alice_parity, bob_parity = block_parity(
                    alice, corrected_bob, old_block
                )

                parity_checks[0] += 1

                while alice_parity != bob_parity:

                    error_position = locate_error(
                        alice,
                        corrected_bob,
                        old_block,
                        parity_checks
                    )

                    corrected_bob[error_position] ^= 1

                    corrections += 1
                    corrected_positions.add(error_position)

                    alice_parity, bob_parity = block_parity(
                        alice, corrected_bob, old_block
                    )

                    parity_checks[0] += 1

        previous_blocks.append(current_blocks)

    return corrected_bob, corrections, parity_checks[0]


# ==========================================
# DEMONSTRATION
# ==========================================

if __name__ == "__main__":

    random.seed(42)

    KEY_LENGTH = 700
    ERROR_PROBABILITY = 0.02

    alice_key = [
        random.randint(0, 1)
        for _ in range(KEY_LENGTH)
    ]

    bob_key = alice_key.copy()

    for i in range(KEY_LENGTH):

        if random.random() < ERROR_PROBABILITY:
            bob_key[i] ^= 1

    errors_before = sum(
        a != b for a, b in zip(alice_key, bob_key)
    )

    qber_before = errors_before / KEY_LENGTH * 100

    print("====== BEFORE RECONCILIATION ======")
    print("Key length:", KEY_LENGTH)
    print("Errors:", errors_before)
    print(f"QBER: {qber_before:.2f} %")

    corrected_bob, corrections, parity_checks = reconcile(
        alice_key, bob_key
    )

    remaining_errors = sum(
        a != b for a, b in zip(alice_key, corrected_bob)
    )

    qber_after = remaining_errors / KEY_LENGTH * 100

    print("\n====== AFTER RECONCILIATION ======")
    print("Correction operations:", corrections)
    print("Parity checks:", parity_checks)
    print("Estimated leakage upper bound:", parity_checks, "bits")
    print("Remaining errors:", remaining_errors)
    print(f"Final QBER: {qber_after:.2f} %")

    if alice_key == corrected_bob:
        print("\nSUCCESS: Alice and Bob keys match!")
    else:
        print("\nWARNING: Some errors remain.")
