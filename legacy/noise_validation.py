
import numpy as np

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import (
    NoiseModel,
    depolarizing_error,
    pauli_error
)

# =====================================
# SIMULATION SETTINGS
# =====================================

N = 2000
rng = np.random.default_rng()

# Generate Alice's bits and bases once
alice_bits = rng.integers(0, 2, N)
alice_bases = rng.choice(["Z", "X"], N)

# Generate Bob's bases once
bob_bases = rng.choice(["Z", "X"], N)

# =====================================
# EXPERIMENT FUNCTION
# =====================================

def run_experiment(name, depol_prob, flip_prob):

    noise_model = NoiseModel()

    if depol_prob > 0 or flip_prob > 0:

        # Depolarizing channel
        depol = depolarizing_error(depol_prob, 1)

        # Bit-flip channel
        flip = pauli_error([
            ("X", flip_prob),
            ("I", 1 - flip_prob)
        ])

        # Combine both errors
        combined_error = depol.compose(flip)

        # Apply to identity gates
        noise_model.add_all_qubit_quantum_error(
            combined_error, ["id"]
        )

    # Create circuit
    qc = QuantumCircuit(N, N)

    # Alice encodes her bits
    for i in range(N):

        if alice_bits[i] == 1:
            qc.x(i)

        if alice_bases[i] == "X":
            qc.h(i)

    # Channel transmission
    for i in range(N):
        qc.id(i)

    # Bob measures
    for i in range(N):

        if bob_bases[i] == "X":
            qc.h(i)

        qc.measure(i, i)

    # Create simulator
    simulator = AerSimulator(
    method="stabilizer",
    noise_model=noise_model
)

    # Explicitly transpile to preserve the noise instructions
    compiled = transpile(
    qc,
    basis_gates=["id", "x", "h"],
    optimization_level=0
)
    # Verify that identity gates are preserved
    print("Compiled circuit operations:")
    print(compiled.count_ops())

    # Run circuit
    result = simulator.run(
        compiled,
        shots=1,
        memory=True
    ).result()

    measurement = result.get_memory()[0]

    measurement = measurement.replace(" ", "")[::-1]

    bob_bits = [int(bit) for bit in measurement]

    # Basis sifting
    alice_key = []
    bob_key = []

    for i in range(N):

        if alice_bases[i] == bob_bases[i]:

            alice_key.append(int(alice_bits[i]))
            bob_key.append(bob_bits[i])

    # Calculate QBER
    errors = sum(
        a != b
        for a, b in zip(alice_key, bob_key)
    )

    qber = (
        errors / len(alice_key) * 100
        if alice_key else 0
    )

    print("\nExperiment:", name)
    print("Sifted bits:", len(alice_key))
    print("Errors:", errors)
    print("QBER:", round(qber, 2), "%")

    return qber


# =====================================
# RUN FOUR EXPERIMENTS
# =====================================

print("\n====== NOISE VALIDATION ======")

results = {}

results["Ideal"] = run_experiment(
    "A - Ideal channel", 0.00, 0.00
)

results["Bit flip"] = run_experiment(
    "B - Bit-flip only", 0.00, 0.02
)

results["Depolarizing"] = run_experiment(
    "C - Depolarizing only", 0.02, 0.00
)

results["Combined"] = run_experiment(
    "D - Combined noise", 0.02, 0.02
)

# =====================================
# FINAL COMPARISON
# =====================================

print("\n====== FINAL COMPARISON ======")

for name, qber in results.items():
    print(f"{name}: {qber:.2f}%")

print("\nNoise validation completed.")
