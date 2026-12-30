> Historical project notes. See the [current installation, results and release status](../README.md).

# BB84 Quantum Key Distribution Simulator

An educational Python/Qiskit simulator for the BB84 prepare-and-measure protocol. It demonstrates state preparation, basis sifting, intercept-resend eavesdropping, simple channel noise, finite-sample estimation examples, Cascade-inspired reconciliation, and Toeplitz hashing.

**Scope:** this is not production QKD software and does not certify or generate a cryptographically secure key. In particular, the X-to-Z phase-error estimate is an educational proxy and the key-budget number is illustrative. They are not a composable finite-key security proof.

## Research objectives

- Show how conjugate BB84 bases produce matching sifted bits on an ideal channel.
- Compare ideal, noisy, intercept-resend, and Eve-plus-noise simulations.
- Demonstrate how sampling, reconciliation, and universal hashing fit into post-processing.
- Make the assumptions and limits of the model visible rather than imply a security guarantee.

## BB84 model

Alice chooses a random bit and basis. The four states are |0⟩, |1⟩ in Z and |+⟩, |−⟩ in X. Bob measures in an independently selected basis. After basis reconciliation, only matching-basis results are retained. A Z subset is revealed for a classical bit-error estimate; X errors are displayed as an educational proxy for phase error.

With unbiased bases, intercept-resend with a uniformly random Eve basis produces an asymptotic QBER near 25% on sifted bits. Finite runs fluctuate around that expectation.

## Architecture

```mermaid
flowchart LR
  A[Alice bits and bases] --> Q[Qiskit BB84 preparation]
  Q --> E{Eve enabled?}
  E -->|No| C[One configured noisy channel]
  E -->|Yes| I[Eve measures and resends]
  I --> C
  C --> B[Bob measurement]
  B --> S[Basis sifting]
  S --> P[Z sample and X error proxy]
  P --> D{Observed threshold}
  D -->|Exceeded| X[Abort post-processing]
  D -->|Within threshold| R[Cascade-inspired reconciliation]
  R --> V{Keys agree?}
  V -->|No| F[Report reconciliation failure]
  V -->|Yes| T[Optional Toeplitz demonstration]
```

See [docs/architecture.md](docs/architecture.md) for protocol, Eve, channel, and post-processing diagrams and details.

## Noise convention

The configured depolarizing and bit-flip probabilities describe **one end-to-end channel application per signal**. With Eve enabled, Eve’s measurement/resend is noiseless and that one noisy channel is applied to the resent qubit before Bob measures. This is a simplified model that keeps scenario exposure comparable; it does not model where Eve intercepts a distributed physical channel or split channel segments.

## Connected educational pipeline

`qkd_pipeline.py` consumes actual simulation outputs in sequence:

1. Generate Alice’s bits and bases, Bob’s bases, and Eve’s bases.
2. Prepare and measure the Qiskit circuits; apply optional Eve and the configured channel.
3. Sift Z and X data, sample the Z candidates, and calculate observed rates.
4. Apply the configured educational QBER threshold. An abort stops post-processing.
5. Pass the remaining Z strings to `cascade_error_correction_v2.reconcile`.
6. Verify that the reconciled strings match. Failure stops hashing.
7. Optionally pass those strings to the Toeplitz demonstration and verify the outputs match.

The simulator locally compares Alice and Bob’s keys to validate the demonstration. A real protocol cannot reveal the whole key for this check; it needs an authenticated correctness-verification method and must account for its leakage. The parity-query count shown by the Cascade-inspired example is a transcript counter, not a proven leakage bound.

The Toeplitz output length is user-selected and capped at the reconciled input-key length because the hash implementation requires output length m <= n. The dashboard and exports report both the requested length and the actual length used (for example, request 128 with 90 input bits yields 90 output bits). Its output is a hash demonstration, **not** a proven number of secret bits. The seeded mode exists for reproducible experiments and is not suitable as cryptographic randomness.

## Statistical and finite-key models

- `parameter_estimation.py` and `finite_key_parameter_estimation.py` implement classical random-sampling examples for Z-bit errors.
- The phase-error calculation treats X-basis errors using a Serfling-style proxy. X and Z measurements are complementary; the code does not derive a quantum sampling/uncertainty bound for the protocol.
- `finite_key_secret_key.py` uses binary entropy, an assumed reconciliation efficiency, and a fixed reserve to create an educational key budget. It lacks a protocol-specific smooth-entropy bound and a composable failure-probability calculation.
- No result is labelled or intended as a certified finite-key secret length.

## Installation (Windows PowerShell)

From this directory:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

`requirements.txt` contains runtime dependencies. `requirements-dev.txt` adds pytest.

## Run the dashboard

```powershell
streamlit run app.py
```

Select one or more scenarios, qubit count, sample fraction, noise parameters, seed, abort threshold, and whether to run the Toeplitz demonstration. Results show counts, QBER, educational bounds/budget, reconciliation status, hash-demo agreement, and requested versus actual Toeplitz output lengths. Download the result table as CSV and detailed results/configuration as JSON.

The default dashboard selection runs all four scenarios. For a quick check, select **Ideal** only and use the minimum qubit count.

## Run tests

```powershell
python -m pytest
```

The tests cover state encoding/measurement, basis sifting, noise statistics against independent channel expectations, seeded simulation behavior, classical bounds, Cascade outcomes, Toeplitz dimensions/agreement, invalid input, pipeline lineage, and abort/failure handling.

## Reproducible experiments

Run a small four-scenario experiment and save raw results plus metadata:

```powershell
python run_experiments.py --qubits 256 --runs 2 --seed 20261210
```

Files are written under `results/generated/` with UTC timestamped names. CSV rows contain per-run observations; JSON contains each run’s configuration and a summary. The optional 95% normal-approximation interval is emitted only for at least 30 repeats. For statistical claims, increase repetitions and justify the interval method. The pre-existing screenshot-transcribed files are retained as historical data, not regenerated evidence.

## Repository map

- `qkd_pipeline.py`, `main_qkd.py`: shared simulation and connected educational pipeline.
- `app.py`: Streamlit UI; delegates simulation to the shared pipeline.
- `cascade_error_correction_v2.py`, `toeplitz_privacy_amplification.py`: existing post-processing demonstrations.
- `finite_key_parameter_estimation.py`, `finite_key_secret_key.py`: explicitly educational estimation and budget.
- `tests/`: pytest test suite.
- `run_experiments.py`: reproducible scenario runner.
- `docs/`: architecture diagrams.
- `results/`: historical and generated result artifacts.
- Early scripts are archived in ../legacy; the integrated application is this folder.

## Security and model limitations

- No authenticated classical channel or message authentication is implemented.
- No composable secrecy/correctness proof or security-parameter budget is implemented.
- No physically realistic device imperfections, loss, detector side channels, or coherent attacks are modeled.
- The QBER threshold is an educational configurable abort rule, not a derived security threshold.
- Reconciliation is Cascade-inspired, not a validated full Cascade implementation; residual errors are detected and reported.
- Toeplitz hashing is universal-hash demonstration code; the output size is not chosen from a proven conditional entropy.
- Seeded simulation mode is for repeatability and must not be used as secure randomness.

## Future research directions

1. Implement one published finite-key BB84 proof with explicit source, attack, sampling, and composability assumptions.
2. Add authenticated public communication and a verified reconciliation transcript/leakage model.
3. Benchmark reconciliation failure and leakage over controlled QBER, block sizes, and seeds.
4. Add loss, detector imperfections, and additional attack models with independent validation.

## Current audit and completion records

- [Baseline](PROJECT_BASELINE.md)
- [Implementation status](IMPLEMENTATION_STATUS.md)
- [Roadmap](PROJECT_ROADMAP.md)
- [Completion tracker](PROJECT_COMPLETION_TRACKER.md)
- [Scientific validation](SCIENTIFIC_VALIDATION.md)
- [Test report](TEST_REPORT.md)
- [Known limitations](KNOWN_LIMITATIONS.md)

## Statistical Validation

BB84 was evaluated across 10 independent runs using 10,000
transmitted qubits per scenario per run under four channel conditions.

The Eve-only mean QBER was 24.96% in the Z basis and 24.82%
in the X basis, close to the idealised theoretical expectation of 25%.

![Statistical Validation](results/qber_statistical_validation.png)

### Experimental Evidence

- [Statistical Validation Report](results/validation_2026-12-28.md)
- [Experimental Data](results/qber_10_runs.csv)
- [Statistical Summary](results/qber_statistics.csv)

### Automated Testing

28 automated tests passed successfully using pytest.

This is an educational simulator, not a certified cryptographic implementation.
