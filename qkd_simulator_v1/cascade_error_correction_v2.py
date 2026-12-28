
import random
from collections import deque


def validate_key(bits, name):
    if not isinstance(bits, list):
        raise TypeError(f"{name} must be a list.")

    if any(type(bit) is not int or bit not in (0, 1) for bit in bits):
        raise ValueError(f"{name} must contain only integer 0 and 1 bits.")


def calculate_parity(bits):
    return sum(bits) % 2


def block_parity(alice, bob, positions):
    alice_parity = calculate_parity([alice[i] for i in positions])
    bob_parity = calculate_parity([bob[i] for i in positions])
    return alice_parity, bob_parity


def locate_error(alice, bob, positions, parity_checks):
    """Locate one error in a block known to have odd parity mismatch."""

    start = 0
    end = len(positions)

    while end - start > 1:
        mid = (start + end) // 2
        left_positions = positions[start:mid]

        alice_parity, bob_parity = block_parity(
            alice, bob, left_positions
        )
        parity_checks[0] += 1

        if alice_parity != bob_parity:
            end = mid
        else:
            start = mid

    return positions[start]


def reconcile(alice, bob, block_size=8, passes=6, seed=42):
    validate_key(alice, "Alice's key")
    validate_key(bob, "Bob's key")

    if len(alice) != len(bob):
        raise ValueError("Alice and Bob keys must have equal lengths.")

    if type(block_size) is not int or type(passes) is not int or block_size < 1 or passes < 1:
        raise ValueError("Block size and passes must be positive.")
    if seed is not None and type(seed) is not int:
        raise ValueError("Seed must be an integer or None.")

    corrected_bob = bob.copy()
    corrections = 0
    parity_checks = [0]

    rng = random.Random(seed)

    # All blocks checked so far, across all passes.
    checked_blocks = []

    def parity_mismatch(block):
        alice_parity, bob_parity = block_parity(
            alice, corrected_bob, block
        )
        parity_checks[0] += 1
        return alice_parity != bob_parity

    def process_queue(initial_block):
        """
        Process a mismatched block and backtrack through every
        previously checked block affected by a correction.
        """
        nonlocal corrections

        queue = deque([initial_block])
        pending = {id(initial_block)}

        while queue:
            block = queue.popleft()
            pending.discard(id(block))

            if not parity_mismatch(block):
                continue

            # An odd parity mismatch guarantees an odd number
            # of errors in this block, allowing binary search.
            error_position = locate_error(
                alice, corrected_bob, block, parity_checks
            )

            corrected_bob[error_position] ^= 1
            corrections += 1

            # A correction can change the parity of any previously
            # checked block containing this position.
            for old_block in checked_blocks:
                if (
                    error_position in old_block
                    and id(old_block) not in pending
                ):
                    queue.append(old_block)
                    pending.add(id(old_block))

    for pass_number in range(passes):
        current_block_size = block_size * (2 ** pass_number)

        positions = list(range(len(alice)))
        rng.shuffle(positions)

        for start in range(0, len(positions), current_block_size):
            block = positions[start:start + current_block_size]

            checked_blocks.append(block)

            if parity_mismatch(block):
                process_queue(block)

    return corrected_bob, corrections, parity_checks[0]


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

    print("====== BEFORE RECONCILIATION ======")
    print("Key length:", KEY_LENGTH)
    print("Errors:", errors_before)
    print(f"QBER: {errors_before / KEY_LENGTH * 100:.2f} %")

    corrected_bob, corrections, parity_checks = reconcile(
        alice_key, bob_key
    )

    remaining_errors = sum(
        a != b for a, b in zip(alice_key, corrected_bob)
    )

    print("\n====== AFTER RECONCILIATION ======")
    print("Correction operations:", corrections)
    print("Parity checks disclosed:", parity_checks)
    print("Remaining errors:", remaining_errors)
    print(f"Final QBER: {remaining_errors / KEY_LENGTH * 100:.2f} %")

    if alice_key == corrected_bob:
        print("\nSUCCESS: Alice and Bob keys match!")
    else:
        print("\nWARNING: Some errors remain.")
