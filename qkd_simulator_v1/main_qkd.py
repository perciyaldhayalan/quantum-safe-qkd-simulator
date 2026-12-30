
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import (
    NoiseModel,
    depolarizing_error,
    pauli_error
)

import random
import secrets
import math


# ==========================================
# PROJECT SETTINGS
# ==========================================

N = 1000

DEPOL_PROB = 0.02
BIT_FLIP_PROB = 0.01

Z_SAMPLE_FRACTION = 0.20


# ==========================================
# STEP 1: RANDOM BIT GENERATION
# ==========================================

def generate_random_bits(n, seed=None):
    """Generate bits; an explicit seed selects reproducible simulation mode."""
    if type(n) is not int or n < 0:
        raise ValueError("Bit count must be a non-negative integer.")
    if seed is not None:
        if type(seed) is not int:
            raise ValueError("Seed must be an integer or None.")
        rng = random.Random(seed)
        return [rng.getrandbits(1) for _ in range(n)]
    return [secrets.randbits(1) for _ in range(n)]


# ==========================================
# STEP 2: QUANTUM NOISE MODEL
# ==========================================

def create_noise_model(depol_prob, flip_prob, phase_prob=0.0):
    if type(phase_prob) not in (float, int) or not 0 <= phase_prob <= 1:
        raise ValueError("Invalid phase-flip probability.")

    if (not isinstance(depol_prob, (int, float))
            or not isinstance(flip_prob, (int, float))
            or not math.isfinite(depol_prob) or not math.isfinite(flip_prob)
            or not 0 <= depol_prob <= 1 or not 0 <= flip_prob <= 1):
        raise ValueError("Noise probabilities must be between 0 and 1.")

    noise_model = NoiseModel()

    if depol_prob > 0 or flip_prob > 0 or phase_prob > 0:

        depol = depolarizing_error(depol_prob, 1)

        flip = pauli_error([
            ("X", flip_prob),
            ("I", 1 - flip_prob)
        ])

        combined_error = depol.compose(flip)
        if phase_prob:
            combined_error = combined_error.compose(
                pauli_error([("Z", phase_prob), ("I", 1 - phase_prob)])
            )

        noise_model.add_all_qubit_quantum_error(
            combined_error,
            ["id"]
        )

    return noise_model


# ==========================================
# STEP 3: ALICE'S QUANTUM CIRCUITS
# ==========================================

def create_alice_circuits(
    alice_bits,
    alice_bases,
    measurement_bases
):

    if not (len(alice_bits) == len(alice_bases) == len(measurement_bases)):
        raise ValueError("Bits and basis arrays must have equal lengths.")
    if any(bit not in (0, 1) for bit in alice_bits + alice_bases + measurement_bases):
        raise ValueError("Bits and bases must contain only binary values.")

    circuits = []

    for i in range(len(alice_bits)):

        qc = QuantumCircuit(1, 1)

        # Encode bit
        if alice_bits[i] == 1:
            qc.x(0)

        # Encode basis
        if alice_bases[i] == 1:
            qc.h(0)

        # Channel noise location
        qc.id(0)

        # Bob's measurement basis
        if measurement_bases[i] == 1:
            qc.h(0)

        qc.measure(0, 0)

        circuits.append(qc)

    return circuits


# ==========================================
# STEP 4: EVE'S RESEND CIRCUITS
# ==========================================

def create_resend_circuits(
    eve_bits,
    eve_bases,
    bob_bases
):

    if not (len(eve_bits) == len(eve_bases) == len(bob_bases)):
        raise ValueError("Eve bits and bases must have equal lengths.")
    if any(bit not in (0, 1) for bit in eve_bits + eve_bases + bob_bases):
        raise ValueError("Bits and bases must contain only binary values.")

    circuits = []

    for i in range(len(eve_bits)):

        qc = QuantumCircuit(1, 1)

        if eve_bits[i] == 1:
            qc.x(0)

        if eve_bases[i] == 1:
            qc.h(0)

        # Eve-to-Bob channel noise location
        qc.id(0)

        if bob_bases[i] == 1:
            qc.h(0)

        qc.measure(0, 0)

        circuits.append(qc)

    return circuits


# ==========================================
# STEP 5: RUN QUANTUM CIRCUITS
# ==========================================

def run_circuits(circuits, depol_prob, flip_prob, seed_simulator=None):

    noise_model = create_noise_model(
        depol_prob,
        flip_prob
    )

    simulator = AerSimulator(
        method="stabilizer",
        noise_model=noise_model
    )

    compiled = transpile(
        circuits,
        basis_gates=["id", "x", "h"],
        optimization_level=0
    )

    result = simulator.run(
        compiled,
        shots=1,
        memory=True,
        seed_simulator=seed_simulator
    ).result()

    measurements = []

    for i in range(len(circuits)):

        memory = result.get_memory(i)

        measurements.append(
            int(memory[0].strip())
        )

    return measurements


# ==========================================
# STEP 6: SEPARATE Z AND X BASIS RESULTS
# ==========================================

def separate_bases(
    alice_bits,
    alice_bases,
    bob_bases,
    bob_results
):

    if not (len(alice_bits) == len(alice_bases) == len(bob_bases) == len(bob_results)):
        raise ValueError("Bits, bases, and measurements must have equal lengths.")

    z_alice = []
    z_bob = []

    x_alice = []
    x_bob = []

    for i in range(len(alice_bits)):

        # Keep only matching measurement bases.
        if alice_bases[i] != bob_bases[i]:
            continue

        if alice_bases[i] == 0:

            # Z basis: raw key candidates
            z_alice.append(alice_bits[i])
            z_bob.append(bob_results[i])

        else:

            # X basis: phase-error estimation data
            x_alice.append(alice_bits[i])
            x_bob.append(bob_results[i])

    return z_alice, z_bob, x_alice, x_bob


# ==========================================
# STEP 7: CALCULATE QBER
# ==========================================

def calculate_qber(alice, bob):

    if len(alice) != len(bob):
        raise ValueError("Alice and Bob strings must have equal lengths.")

    if len(alice) == 0:
        return None

    errors = sum(
        a != b for a, b in zip(alice, bob)
    )

    return errors / len(alice) * 100



# ==========================================
# STEP 8: PHASE-ERROR ESTIMATION
# ==========================================

def estimate_phase_error(x_alice, x_bob, z_key_length, epsilon=1e-6):
    """
    Educational Serfling-style upper bound for the phase-error
    rate in the remaining Z-basis key.

    This is not a complete finite-key BB84 security proof.
    """
    if len(x_alice) != len(x_bob):
        raise ValueError("X-basis key lengths must match.")
    if not x_alice or z_key_length <= 0:
        return None
    if not 0 < epsilon < 1:
        raise ValueError("Epsilon must be between 0 and 1.")
    if any(bit not in (0, 1) for bit in x_alice + x_bob):
        raise ValueError("Keys must contain only binary bits.")

    test_size = len(x_alice)
    total_size = test_size + z_key_length
    errors = sum(a != b for a, b in zip(x_alice, x_bob))
    observed_x_error = errors / test_size

    deviation = math.sqrt(
        (total_size - test_size + 1)
        / (2 * test_size * total_size)
        * math.log(1 / epsilon)
    )

    population_upper = min(1.0, observed_x_error + deviation)

    z_key_upper = min(
        1.0,
        (total_size * population_upper - test_size * observed_x_error)
        / z_key_length
    )

    max_phase_errors = min(
        z_key_length,
        math.ceil(z_key_length * z_key_upper)
    )

    return {
        "x_test_size": test_size,
        "x_errors": errors,
        "observed_x_qber": observed_x_error * 100,
        "epsilon": epsilon,
        "deviation": deviation,
        "z_key_length": z_key_length,
        "max_phase_errors": max_phase_errors,
        "phase_error_upper": max_phase_errors / z_key_length * 100
    }


# ==========================================
# STEP 8: RANDOM Z-BASIS TEST SAMPLE
# ==========================================

def sample_z_key(alice_z, bob_z, sample_fraction=0.20, seed=None):

    if len(alice_z) != len(bob_z):
        raise ValueError("Z-basis key lengths do not match.")
    if any(bit not in (0, 1) for bit in alice_z + bob_z):
        raise ValueError("Keys must contain only binary bits.")

    if len(alice_z) < 2:
        raise ValueError("Insufficient Z-basis bits.")

    if not 0 < sample_fraction < 1:
        raise ValueError("Invalid sample fraction.")

    total = len(alice_z)

    sample_size = int(total * sample_fraction)

    sample_size = max(
        1,
        min(sample_size, total - 1)
    )

    # Random sample without replacement
    sampler = random.Random(seed) if seed is not None else secrets.SystemRandom()
    sample_positions = set(sampler.sample(range(total), sample_size))

    alice_sample = []
    bob_sample = []

    alice_remaining = []
    bob_remaining = []

    for i in range(total):

        if i in sample_positions:

            alice_sample.append(alice_z[i])
            bob_sample.append(bob_z[i])

        else:

            alice_remaining.append(alice_z[i])
            bob_remaining.append(bob_z[i])

    errors = sum(
        a != b
        for a, b in zip(alice_sample, bob_sample)
    )

    sample_qber = errors / sample_size * 100

    return {
        "sample_size": sample_size,
        "sample_errors": errors,
        "sample_qber": sample_qber,
        "alice_remaining": alice_remaining,
        "bob_remaining": bob_remaining
    }


# ==========================================
# STEP 9: RUN ONE EXPERIMENT
# ==========================================

def run_experiment(
    experiment_name,
    eve_enabled,
    depol_prob,
    flip_prob,
    alice_bits,
    alice_bases,
    bob_bases,
    eve_bases,
    sample_fraction=None,
    seed=None
):

    print("\nRunning:", experiment_name)

    # Eve intercepts and resends if enabled.
    if eve_enabled:

        eve_circuits = create_alice_circuits(
            alice_bits,
            alice_bases,
            eve_bases
        )

        eve_bits = run_circuits(
            eve_circuits,
            0.0,
            0.0,
            seed_simulator=None if seed is None else seed + 1
        )

        bob_circuits = create_resend_circuits(
            eve_bits,
            eve_bases,
            bob_bases
        )

    else:

        bob_circuits = create_alice_circuits(
            alice_bits,
            alice_bases,
            bob_bases
        )

    bob_results = run_circuits(
        bob_circuits,
        depol_prob,
        flip_prob,
        seed_simulator=None if seed is None else seed + 2
    )

    # Separate matching Z and X bases.
    z_alice, z_bob, x_alice, x_bob = separate_bases(
        alice_bits,
        alice_bases,
        bob_bases,
        bob_results
    )

    # Calculate Z and X error rates.
    z_qber = calculate_qber(z_alice, z_bob)
    x_qber = calculate_qber(x_alice, x_bob)

    # Estimate Z-basis bit-error rate using a test sample.
    if len(z_alice) >= 2:

        z_sample = sample_z_key(
            z_alice,
            z_bob,
            Z_SAMPLE_FRACTION if sample_fraction is None else sample_fraction,
            seed=None if seed is None else seed + 3
        )

    else:

        z_sample = None

    # Estimate phase errors in the Z bits left after the Z-basis test.
    if z_sample is not None and len(x_alice) > 0:
        phase_estimation = estimate_phase_error(
            x_alice,
            x_bob,
            len(z_sample["alice_remaining"]),
            epsilon=1e-6
        )
    else:
        phase_estimation = None

    return {
        "name": experiment_name,
        "z_length": len(z_alice),
        "x_length": len(x_alice),
        "z_qber": z_qber,
        "x_qber": x_qber,
        "z_sample": z_sample,
        "phase_estimation": phase_estimation
    }


# ==========================================
# STEP 10: MAIN PROGRAM
# ==========================================

def main():

    print("==========================================")
    print(" BB84 BASIS SEPARATION SIMULATOR")
    print("==========================================")

    print("\nGenerating Alice's random bits and bases...")

    alice_bits = generate_random_bits(N)
    alice_bases = generate_random_bits(N)
    bob_bases = generate_random_bits(N)
    eve_bases = generate_random_bits(N)

    experiments = [

        ("A - Ideal", False, 0.0, 0.0),

        ("B - Noise only", False,
         DEPOL_PROB, BIT_FLIP_PROB),

        ("C - Eve only", True, 0.0, 0.0),

        ("D - Eve + Noise", True,
         DEPOL_PROB, BIT_FLIP_PROB)

    ]

    results = []

    for name, eve, depol, flip in experiments:

        result = run_experiment(
            name,
            eve,
            depol,
            flip,
            alice_bits,
            alice_bases,
            bob_bases,
            eve_bases
        )

        results.append(result)

    # ======================================
    # FINAL COMPARISON
    # ======================================

    print("\n==========================================")
    print(" Z AND X BASIS COMPARISON")
    print("==========================================")

    print(
        f"{'Experiment':<19}"
        f"{'Z bits':<10}"
        f"{'X bits':<10}"
        f"{'Z QBER':<12}"
        f"{'X QBER':<12}"
    )

    print("-" * 63)

    for result in results:

        z_rate = (
            f"{result['z_qber']:.2f}%"
            if result["z_qber"] is not None
            else "N/A"
        )

        x_rate = (
            f"{result['x_qber']:.2f}%"
            if result["x_qber"] is not None
            else "N/A"
        )

        print(
            f"{result['name']:<19}"
            f"{result['z_length']:<10}"
            f"{result['x_length']:<10}"
            f"{z_rate:<12}"
            f"{x_rate:<12}"
        )

    # ======================================
    # PARAMETER ESTIMATION SUMMARY
    # ======================================

    print("\n====== PARAMETER ESTIMATION SUMMARY ======")

    for result in results:

        print("\n", result["name"])

        print("Z-basis raw key length:", result["z_length"])
        print("X-basis phase-test bits:", result["x_length"])

        print(
            "Z-basis overall QBER:",
            f"{result['z_qber']:.2f}%"
            if result["z_qber"] is not None
            else "N/A"
        )

        print(
            "X-basis observed error rate:",
            f"{result['x_qber']:.2f}%"
            if result["x_qber"] is not None
            else "N/A"
        )

        if result["z_sample"] is not None:

            sample = result["z_sample"]

            print("\nZ-basis test sample:")
            print("Sample size:", sample["sample_size"])
            print("Sample errors:", sample["sample_errors"])
            print(
                "Sample QBER:",
                f"{sample['sample_qber']:.2f}%"
            )

            print(
                "Z bits remaining:",
                len(sample["alice_remaining"])
            )

        phase = result["phase_estimation"]
        if phase is not None:
            print("\nX-basis phase-error estimation:")
            print("X test bits:", phase["x_test_size"])
            print("Observed X errors:", phase["x_errors"])
            print("Observed X error rate:", f'{phase["observed_x_qber"]:.2f}%')
            print("Statistical epsilon:", phase["epsilon"])
            print("Maximum estimated Z-key phase errors:", phase["max_phase_errors"])
            print("Upper phase-error rate:", f'{phase["phase_error_upper"]:.2f}%')
        else:
            print("\nPhase-error estimate unavailable (insufficient data).")

    print("\n==========================================")
    print(" BASIS SEPARATION COMPLETED")
    print("==========================================")

    print("Z basis is reserved for key generation.")
    print("X basis is used for phase-error estimation.")
    print("Z sample bits are sacrificed after comparison.")

    print("\nPhase-error bounds are educational estimates only.")
    print("No final secure key has been generated yet.")
    print("A complete finite-key security proof is still required.")


if __name__ == "__main__":
    main()

def measure_groups(bits, bases, targets, depol, flip, phase, seed):
    """Batch identical preparations and measurements into independent Aer shots."""
    groups = {}
    for i, state in enumerate(zip(bits, bases, targets, strict=True)):
        groups.setdefault(state, []).append(i)
    backend = AerSimulator(method="stabilizer", max_parallel_threads=1,
                           noise_model=create_noise_model(depol, flip, phase))
    # Aer can advance the seed once per noisy shot. Reserve disjoint ranges.
    stride = 1 << 24
    if len(bits) >= stride:
        raise ValueError("Grouped execution supports fewer than 2**24 signals.")
    outputs = [0] * len(bits)
    for index, ((bit, basis, target), positions) in enumerate(groups.items()):
        circuit = create_alice_circuits([bit], [basis], [target])[0]
        result = backend.run(circuit, shots=len(positions), memory=True,
                             seed_simulator=None if seed is None else (seed + index) * stride).result()
        for pos, value in zip(positions, result.get_memory(), strict=True):
            outputs[pos] = int(value)
    return outputs
