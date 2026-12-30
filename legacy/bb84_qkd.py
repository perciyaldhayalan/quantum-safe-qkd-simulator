
import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

# --------------------------------
# STEP 1: INITIALIZE THE SIMULATION
# --------------------------------

NUMBER_OF_QUBITS = 1000

rng = np.random.default_rng()

# --------------------------------
# STEP 2: ALICE GENERATES RANDOM BITS
# --------------------------------

alice_bits = rng.integers(0, 2, NUMBER_OF_QUBITS)

# Alice randomly chooses Z or X basis
alice_bases = rng.choice(
    ["Z", "X"],
    NUMBER_OF_QUBITS
)

# --------------------------------
# STEP 3: BOB CHOOSES RANDOM BASES
# --------------------------------

bob_bases = rng.choice(
    ["Z", "X"],
    NUMBER_OF_QUBITS
)

# --------------------------------
# STEP 4: CREATE QUANTUM CIRCUIT
# --------------------------------

qc = QuantumCircuit(NUMBER_OF_QUBITS, NUMBER_OF_QUBITS)

# Alice encodes her bits
for i in range(NUMBER_OF_QUBITS):

    # Encode bit 1
    if alice_bits[i] == 1:
        qc.x(i)

    # Encode using X basis
    if alice_bases[i] == "X":
        qc.h(i)

# --------------------------------
# STEP 5: BOB MEASURES THE QUBITS
# --------------------------------

for i in range(NUMBER_OF_QUBITS):

    # Convert X basis to Z basis
    if bob_bases[i] == "X":
        qc.h(i)

    # Measure qubit
    qc.measure(i, i)

# --------------------------------
# STEP 6: RUN QUANTUM SIMULATOR
# --------------------------------

simulator = AerSimulator()

job = simulator.run(
    qc,
    shots=1,
    memory=True
)

result = job.result()

# Retrieve measurement results
measurement = result.get_memory(qc)[0]

# Reverse order to match qubit indices
bob_bits = [int(bit) for bit in measurement[::-1]]

# --------------------------------
# STEP 7: BASIS SIFTING
# --------------------------------

sifted_alice_key = []
sifted_bob_key = []

matching_positions = []

for i in range(NUMBER_OF_QUBITS):

    if alice_bases[i] == bob_bases[i]:

        matching_positions.append(i)

        sifted_alice_key.append(int(alice_bits[i]))
        sifted_bob_key.append(bob_bits[i])

# --------------------------------
# STEP 8: CALCULATE QBER
# --------------------------------

errors = sum(
    a != b
    for a, b in zip(sifted_alice_key, sifted_bob_key)
)

if len(sifted_alice_key) > 0:
    qber = (errors / len(sifted_alice_key)) * 100
else:
    qber = 0

# --------------------------------
# STEP 9: DISPLAY RESULTS
# --------------------------------

print("\n========== BB84 SIMULATION ==========")

print("Total qubits:", NUMBER_OF_QUBITS)

print("Matching bases:", len(matching_positions))

print("Discarded bits:",
      NUMBER_OF_QUBITS - len(matching_positions))

print("Sifted key length:", len(sifted_alice_key))

print("Number of errors:", errors)

print("QBER:", round(qber, 2), "%")

print("\nAlice's sifted key (first 30 bits):")
print("".join(map(str, sifted_alice_key[:30])))

print("\nBob's sifted key (first 30 bits):")
print("".join(map(str, sifted_bob_key[:30])))

print("\n=====================================")
