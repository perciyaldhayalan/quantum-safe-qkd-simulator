
import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

# -------------------------------
# SIMULATION SETTINGS
# -------------------------------

NUMBER_OF_QUBITS = 1000

rng = np.random.default_rng()

# -------------------------------
# ALICE GENERATES BITS AND BASES
# -------------------------------

alice_bits = rng.integers(0, 2, NUMBER_OF_QUBITS)

alice_bases = rng.choice(
    ["Z", "X"], NUMBER_OF_QUBITS
)

# -------------------------------
# EVE CHOOSES RANDOM BASES
# -------------------------------

eve_bases = rng.choice(
    ["Z", "X"], NUMBER_OF_QUBITS
)

# -------------------------------
# BOB CHOOSES RANDOM BASES
# -------------------------------

bob_bases = rng.choice(
    ["Z", "X"], NUMBER_OF_QUBITS
)

# One classical bit per Eve measurement
# and one per Bob measurement
qc = QuantumCircuit(
    NUMBER_OF_QUBITS,
    2 * NUMBER_OF_QUBITS
)

# -------------------------------
# ALICE ENCODE
# -------------------------------

for i in range(NUMBER_OF_QUBITS):

    if alice_bits[i] == 1:
        qc.x(i)

    if alice_bases[i] == "X":
        qc.h(i)

# -------------------------------
# EVE INTERCEPTS AND RESENDS
# -------------------------------

for i in range(NUMBER_OF_QUBITS):

    # Eve measures in her chosen basis
    if eve_bases[i] == "X":
        qc.h(i)

    # Eve measures the qubit
    qc.measure(i, i)

    # Eve prepares a new qubit
    qc.reset(i)

    # Recreate the measured bit
    with qc.if_test((qc.clbits[i], 1)):
        qc.x(i)

    # Encode the resent state in Eve's basis
    if eve_bases[i] == "X":
        qc.h(i)

# -------------------------------
# BOB MEASURES
# -------------------------------

for i in range(NUMBER_OF_QUBITS):

    if bob_bases[i] == "X":
        qc.h(i)

    # Bob stores results separately
    qc.measure(i, NUMBER_OF_QUBITS + i)

# -------------------------------
# RUN SIMULATION
# -------------------------------

simulator = AerSimulator()

job = simulator.run(
    qc,
    shots=1,
    memory=True
)

result = job.result()

memory = result.get_memory(qc)[0]

# Remove spaces and reverse bit order
memory = memory.replace(" ", "")[::-1]

bob_bits = [
    int(memory[NUMBER_OF_QUBITS + i])
    for i in range(NUMBER_OF_QUBITS)
]

# -------------------------------
# BASIS SIFTING
# -------------------------------

alice_key = []
bob_key = []

for i in range(NUMBER_OF_QUBITS):

    if alice_bases[i] == bob_bases[i]:

        alice_key.append(int(alice_bits[i]))
        bob_key.append(bob_bits[i])

# -------------------------------
# QBER CALCULATION
# -------------------------------

errors = sum(
    a != b for a, b in zip(alice_key, bob_key)
)

qber = (
    errors / len(alice_key) * 100
    if alice_key else 0
)

# -------------------------------
# DISPLAY RESULTS
# -------------------------------

print("\n====== BB84 WITH EVE ======")

print("Total qubits:", NUMBER_OF_QUBITS)

print("Sifted key length:", len(alice_key))

print("Errors detected:", errors)

print("QBER:", round(qber, 2), "%")

if qber > 11:
    print("SECURITY ALERT: Possible eavesdropping!")
else:
    print("No breach detected by this simplified threshold.")

print("===========================\n")
