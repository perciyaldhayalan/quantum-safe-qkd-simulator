
import random

# --------------------------------
# STEP 1: GENERATE ALICE'S KEY
# --------------------------------

random.seed(42)

KEY_LENGTH = 700

alice_key = [random.randint(0, 1) for _ in range(KEY_LENGTH)]

# --------------------------------
# STEP 2: CREATE BOB'S KEY
# --------------------------------

bob_key = alice_key.copy()

# Introduce a small number of errors
# Introduce at most one error per 7-bit block
error_probability = 0.06

for start in range(0, len(bob_key), 7):

    if random.random() < error_probability:

        error_position = random.randint(start, start + 6)

        bob_key[error_position] ^= 1

# --------------------------------
# STEP 3: CALCULATE INITIAL QBER
# --------------------------------

initial_errors = sum(
    a != b for a, b in zip(alice_key, bob_key)
)

initial_qber = (initial_errors / KEY_LENGTH) * 100

print("====== BEFORE ERROR CORRECTION ======")
print("Key length:", KEY_LENGTH)
print("Errors:", initial_errors)
print("QBER:", round(initial_qber, 2), "%")


# --------------------------------
# STEP 4: HAMMING ERROR CORRECTION
# --------------------------------

def calculate_syndrome(block):

    s1 = block[0] ^ block[2] ^ block[4] ^ block[6]
    s2 = block[1] ^ block[2] ^ block[5] ^ block[6]
    s3 = block[3] ^ block[4] ^ block[5] ^ block[6]

    # Convert syndrome into error position
    syndrome = s1 + (s2 * 2) + (s3 * 4)

    return syndrome


def error_correction(alice, bob):

    corrected_bob = bob.copy()

    corrected_blocks = 0
    uncorrectable_blocks = 0

    # Process key in blocks of 7 bits
    for start in range(0, len(alice), 7):

        alice_block = alice[start:start + 7]
        bob_block = corrected_bob[start:start + 7]

        # Skip incomplete blocks
        if len(alice_block) < 7:
            continue

        # Calculate Alice's and Bob's syndromes
        alice_syndrome = calculate_syndrome(alice_block)
        bob_syndrome = calculate_syndrome(bob_block)

        # Difference identifies the error position
        error_position = alice_syndrome ^ bob_syndrome

        if error_position != 0:

            # Correct the identified bit
            corrected_bob[start + error_position - 1] ^= 1

            corrected_blocks += 1

    return corrected_bob, corrected_blocks


# --------------------------------
# STEP 5: APPLY ERROR CORRECTION
# --------------------------------

corrected_key, corrected_blocks = error_correction(
    alice_key,
    bob_key
)

# --------------------------------
# STEP 6: VERIFY CORRECTED KEY
# --------------------------------

remaining_errors = sum(
    a != b for a, b in zip(alice_key, corrected_key)
)

final_qber = (remaining_errors / KEY_LENGTH) * 100

print("\n====== AFTER ERROR CORRECTION ======")
print("Corrected blocks:", corrected_blocks)
print("Remaining errors:", remaining_errors)
print("Final QBER:", round(final_qber, 2), "%")

if alice_key == corrected_key:
    print("\nSUCCESS: Alice and Bob have matching keys!")
else:
    print("\nSome errors remain. More reconciliation is required.")
