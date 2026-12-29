
import secrets


# ==========================================
# STEP 1: TOEPLITZ HASHING FUNCTION
# ==========================================

def toeplitz_hash(input_key, seed, output_length):

    input_length = len(input_key)

    if len(seed) != input_length + output_length - 1:
        raise ValueError("Invalid Toeplitz seed length.")

    if output_length < 1 or output_length > input_length:
        raise ValueError("Invalid output length.")

    output = []

    for i in range(output_length):

        value = 0

        for j in range(input_length):

            matrix_value = seed[i - j + input_length - 1]

            value ^= matrix_value & input_key[j]

        output.append(value)

    return output


# ==========================================
# STEP 2: PRIVACY AMPLIFICATION
# ==========================================

def privacy_amplify(alice_key, bob_key, output_length):

    if alice_key != bob_key:
        raise ValueError("Alice and Bob keys do not match.")

    if not alice_key:
        raise ValueError("Input key cannot be empty.")

    if any(bit not in (0, 1) for bit in alice_key):
        raise ValueError("Keys must contain only binary bits.")

    input_length = len(alice_key)

    if output_length < 1 or output_length > input_length:
        raise ValueError("Invalid output key length.")

    # Generate public random Toeplitz seed.
    seed_length = input_length + output_length - 1

    seed = [
        secrets.randbits(1)
        for _ in range(seed_length)
    ]

    # Alice applies Toeplitz hashing.
    alice_final_key = toeplitz_hash(
        alice_key,
        seed,
        output_length
    )

    # Bob uses the SAME public seed.
    bob_final_key = toeplitz_hash(
        bob_key,
        seed,
        output_length
    )

    return alice_final_key, bob_final_key, seed


# ==========================================
# STEP 3: STANDALONE DEMONSTRATION
# ==========================================

if __name__ == "__main__":

    print("====== TOEPLITZ PRIVACY AMPLIFICATION ======")

    # Example input key for testing only.
    alice_key = [
        secrets.randbits(1)
        for _ in range(700)
    ]

    bob_key = alice_key.copy()

    output_length = 256

    print("Alice and Bob keys match!")

    print("Original key length:", len(alice_key))
    print("Demonstration output length:", output_length)

    alice_final, bob_final, seed = privacy_amplify(
        alice_key,
        bob_key,
        output_length
    )

    print("Random seed length:", len(seed))

    print("\n====== FINAL HASHED KEYS ======")

    print("Alice's final key:")
    print("".join(map(str, alice_final)))

    print("\nBob's final key:")
    print("".join(map(str, bob_final)))

    print("\nFinal key length:", len(alice_final), "bits")

    if alice_final == bob_final:
        print("\nSUCCESS: Both parties generated identical keys!")
    else:
        print("\nERROR: Final keys do not match!")
