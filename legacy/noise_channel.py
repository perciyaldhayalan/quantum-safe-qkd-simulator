
import numpy as np

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit_aer.noise import (
    NoiseModel,
    depolarizing_error,
    pauli_error
)

# =====================================
# STEP 1: SIMULATION SETTINGS
# =====================================

NUMBER_OF_QUBITS = 1000

# Noise probabilities
DEPOLARIZING_PROBABILITY = 0.02
BIT_FLIP_PROBABILITY = 0.01

rng = np.random.default_rng()

# =====================================
# STEP 2: ALICE GENERATES RANDOM DATA
# =====================================

alice_bits = rng.integers(
    0, 2, NUMBER_OF_QUBITS
)

alice_bases = rng.choice(
    ["Z", "X"], NUMBER_OF_QUBITS
)

# =====================================
# STEP 3: BOB CHOOSES RANDOM BASES
# =====================================

bob_bases = rng.choice(
    ["Z", "X"], NUMBER_OF_QUBITS
)

# =====================================
# STEP 4: CREATE NOISE MODEL
# =====================================

# Depolarizing noise
depolarizing = depolarizing_error(
    DEPOLARIZING_PROBABILITY, 1
)

# Bit-flip noise
bit_flip = pauli_error([
    ("X", BIT_FLIP_PROBABILITY),
    ("I", 1 - BIT_FLIP_PROBABILITY)
])

# Combine both noise processes
channel_error = depolarizing.compose(bit_flip)

# Apply noise only to identity gates
noise_model = NoiseModel()

noise_model.add_all_qubit_quantum_error(
    channel_error, ["id"]
)

# =====================================
# STEP 5: ALICE ENCODE AND TRANSMIT
# =====================================

qc = QuantumCircuit(
    NUMBER_OF_QUBITS,
    NUMBER_OF_QUBITS
)

for i in range(NUMBER_OF_QUBITS):

    if alice_bits[i] == 1:
        qc.x(i)

    if alice_bases[i] == "X":
        qc.h(i)

# =====================================
# STEP 6: SIMULATE CHANNEL TRANSMISSION
# =====================================

for i in range(NUMBER_OF_QUBITS):
    qc.id(i)

# =====================================
# STEP 7: BOB MEASURES
# =====================================

for i in range(NUMBER_OF_QUBITS):

    if bob_bases[i] == "X":
        qc.h(i)

    qc.measure(i, i)

# =====================================
# STEP 8: RUN AER SIMULATOR
# =====================================

simulator = AerSimulator(
    noise_model=noise_model
)

job = simulator.run(
    qc,
    shots=1,
    memory=True
)

result = job.result()

measurement = result.get_memory(qc)[0]

measurement = measurement.replace(" ", "")[::-1]

bob_bits = [
    int(bit) for bit in measurement
]

# =====================================
# STEP 9: BASIS SIFTING
# =====================================

alice_key = []
bob_key = []

for i in range(NUMBER_OF_QUBITS):

    if alice_bases[i] == bob_bases[i]:

        alice_key.append(int(alice_bits[i]))
        bob_key.append(bob_bits[i])

# =====================================
# STEP 10: CALCULATE QBER
# =====================================

errors = sum(
    a != b
    for a, b in zip(alice_key, bob_key)
)

qber = (
    errors / len(alice_key) * 100
    if alice_key else 0
)

# =====================================
# STEP 11: DISPLAY RESULTS
# =====================================

print("\n====== QUANTUM CHANNEL NOISE ======")

print("Total qubits:", NUMBER_OF_QUBITS)

print(
    "Depolarizing probability:",
    DEPOLARIZING_PROBABILITY * 100, "%"
)

print(
    "Bit-flip probability:",
    BIT_FLIP_PROBABILITY * 100, "%"
)

print("Sifted key length:", len(alice_key))

print("Detected errors:", errors)

print("QBER:", round(qber, 2), "%")

if qber > 11:
    print("WARNING: QBER exceeds threshold!")
else:
    print("Channel QBER is below threshold.")

print("===================================\n")
