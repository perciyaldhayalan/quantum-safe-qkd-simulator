# Simulator Architecture and Protocol Flows

## Component architecture

```mermaid
flowchart TB
  UI[Streamlit app.py] --> PIPE[qkd_pipeline.py]
  CLI[run_experiments.py] --> PIPE
  PIPE --> CORE[main_qkd.py: Qiskit/Aer, sifting, sampling]
  PIPE --> EC[cascade_error_correction_v2.py]
  PIPE --> EST[finite_key_parameter_estimation.py]
  PIPE --> BUDGET[finite_key_secret_key.py]
  PIPE --> PA[toeplitz_privacy_amplification.py]
  TESTS[pytest tests/] --> PIPE
  TESTS --> CORE
  TESTS --> EC
  TESTS --> PA
```

`app.py` contains presentation and configuration controls. The CLI experiment runner and dashboard call the same `run_pipeline` entry point. The root-level duplicated Python examples are retained for history/learning and are not imported by this app.

## BB84 message flow

```mermaid
sequenceDiagram
  participant A as Alice
  participant Q as Quantum channel
  participant B as Bob
  A->>Q: Prepare bit in random Z/X basis
  Q->>B: Transmit qubit
  B->>B: Measure in random Z/X basis
  A-->>B: Reconcile basis choices (simulated locally)
  A-->>B: Reveal random Z test subset (simulated locally)
  Note over A,B: Keep matching-basis data; compare observed errors
```

## Intercept-resend model

```mermaid
flowchart LR
  A[Alice prepares state] --> E[Eve chooses random basis]
  E --> M[Eve measures and records bit]
  M --> R[Eve prepares new state in her basis]
  R --> N[One configured channel-noise application]
  N --> B[Bob measures in random basis]
```

Eve’s measurement/resend is an intercept-resend attack. The model does not include coherent attacks, loss selection, detector behavior, or an authenticated classical channel.

## Noise model

```mermaid
flowchart LR
  S[Prepared state or Eve resend] --> D[Qiskit Aer depolarizing error]
  D --> X[Pauli-X bit-flip error]
  X --> M[Bob basis rotation and measurement]
```

The order is configured with `depolarizing_error(...).compose(pauli_error(...))` and attached to an identity gate. The dashboard uses the probabilities once per transmitted signal. Eve’s preceding measurement is noiseless so Eve and non-Eve scenarios receive one configured noise application each.

## Post-processing and aborts

```mermaid
flowchart TD
  S[Sifted Z and X strings] --> Z[Reveal random Z sample]
  S --> PH[X error statistic -> educational phase proxy]
  Z --> T{Sample Z or X rate over threshold?}
  PH --> T
  T -->|Yes| A[Abort; skip correction and hashing]
  T -->|No| EC[Cascade-inspired correction on remaining Z strings]
  EC --> V{Alice and Bob strings equal?}
  V -->|No| F[Report failure; skip hashing]
  V -->|Yes| PA[Optional Toeplitz hash demonstration]
```

The pipeline’s local equality check exists for simulation validation only. The parity query counter is not a proven leakage bound. The phase proxy and educational key budget are not used to certify the chosen Toeplitz output length.
