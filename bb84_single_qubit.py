
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

# Alice chooses a secret bit
alice_bit = 1

# Alice chooses her encoding basis
alice_basis = "X"

# Create a quantum circuit
qc = QuantumCircuit(1, 1)

# Encode Alice's bit
if alice_bit == 1:
    qc.x(0)

# Encode using X basis
if alice_basis == "X":
    qc.h(0)

# Bob chooses his measurement basis
bob_basis = "X"

# Convert X basis measurement into Z basis
if bob_basis == "X":
    qc.h(0)

# Measure
qc.measure(0, 0)

# Simulate
simulator = AerSimulator()
result = simulator.run(qc, shots=100).result()

counts = result.get_counts()

print("Alice's bit:", alice_bit)
print("Alice's basis:", alice_basis)
print("Bob's basis:", bob_basis)
print("Measurement results:", counts)
