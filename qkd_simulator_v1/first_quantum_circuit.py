
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

# Create a quantum circuit with one qubit
qc = QuantumCircuit(1, 1)

# Apply Hadamard gate
qc.h(0)

# Measure the qubit
qc.measure(0, 0)

# Create quantum simulator
simulator = AerSimulator()

# Run the circuit 1000 times
job = simulator.run(qc, shots=1000)

# Get results
result = job.result()
counts = result.get_counts()

print("Quantum Measurement Results:")
print(counts)

# Display circuit
print(qc.draw())
