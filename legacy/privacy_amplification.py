
import hashlib

# --------------------------------
# STEP 1: IMPORT CORRECTED KEYS
# --------------------------------

from error_correction import alice_key, corrected_key

alice_corrected_key = alice_key
bob_corrected_key = corrected_key

print("====== PRIVACY AMPLIFICATION ======")

# --------------------------------
# STEP 2: VERIFY KEY AGREEMENT
# --------------------------------

if alice_corrected_key != bob_corrected_key:
    print("ERROR: Alice and Bob keys do not match.")
    raise SystemExit

print("Alice and Bob keys match!")
print("Original key length:", len(alice_corrected_key))

# --------------------------------
# STEP 3: CONVERT BINARY KEY TO STRING
# --------------------------------

alice_key_string = ''.join(map(str, alice_corrected_key))
bob_key_string = ''.join(map(str, bob_corrected_key))

# --------------------------------
# STEP 4: APPLY SHA-256
# --------------------------------

alice_final_key = hashlib.sha256(
    alice_key_string.encode("utf-8")
).hexdigest()

bob_final_key = hashlib.sha256(
    bob_key_string.encode("utf-8")
).hexdigest()

# --------------------------------
# STEP 5: VERIFY FINAL SECRET KEYS
# --------------------------------

print("\n====== FINAL SECRET KEY ======")

print("Alice's SHA-256 key:", alice_final_key)
print("Bob's SHA-256 key:  ", bob_final_key)

print("Final key length:", len(alice_final_key) * 4, "bits")

if alice_final_key == bob_final_key:
    print("\nSUCCESS: Both parties generated the same final key!")
else:
    print("\nERROR: Final keys do not match.")
