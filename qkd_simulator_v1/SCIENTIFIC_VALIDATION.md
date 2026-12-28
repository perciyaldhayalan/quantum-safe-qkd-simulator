# Scientific Validation Notes

## BB84 states

The simulator encodes a Z bit with an X gate when needed. For X basis it applies H after the bit encoding, producing |+⟩ for bit 0 and |−⟩ for bit 1. Bob applies H before computational-basis measurement for X-basis measurements. Matching-basis ideal smoke tests returned the sent bits exactly.

## Intercept-resend expectation

For unbiased independent Alice/Eve bases and sifted Alice/Bob positions, Eve uses the wrong basis with probability 1/2; conditioned on that event, Bob has error probability 1/2. The expected sifted QBER is therefore 1/4. One seeded 128-qubit check observed 24.24% Z QBER. Automated test uses a broad 10–40% interval because finite samples fluctuate.

## Channel noise

The model composes a single-qubit depolarizing channel with a Pauli-X bit-flip channel and applies the composition to an identity gate. For Qiskit Aer’s depolarizing parameter p_d, the Pauli probability that anticommutes with a given BB84 basis contributes p_d/2 measurement error. With independent bit-flip probability p_x:

- Z basis: p_Z = p_d/2 + p_x - 2(p_d/2)p_x.
- X basis: p_X = p_d/2, since the X operation commutes with X-basis states.

At p_d=0.02, p_x=0.01, expected rates are 1.98% for Z and 1.00% for X. In one fixed-seed test with 600 states per basis, observed rates were 1.833% and 0.833%. This supports the channel wiring for that configuration; it is not a full parameter sweep.

The configured channel is applied once per signal after Eve’s possible resend. This makes dashboard scenarios comparable under a simplified model. A physical channel with Eve at an intermediate location could require splitting and composing segment channels; this simulator does not model that placement.

## Classical Z sampling

For a uniformly selected sample without replacement from a fixed binary population, the Serfling-style deviation used in `finite_key_parameter_estimation.py` has the form:

\[
\delta = \sqrt{\frac{N-n+1}{2nN}\ln(1/\epsilon)}
\]

where N is the population size, n the sample size, and epsilon the one-sided failure probability. The implementation applies a population-rate upper deviation, converts it to an integer remaining-error bound, and rounds upward. This is a **classical** finite-population estimate and is appropriate only for the sampled Z-basis bit-error indicators under its sampling assumptions. Serfling’s inequality is also used within protocol-specific quantum proofs, but that use relies on the proof’s mapping and assumptions; it does not make any direct X-to-Z substitution automatically valid. [Serfling-bound application](https://www.nature.com/articles/s41534-019-0142-2)

## Phase error and key budget

The project treats observed X-basis mismatch as a Serfling-style proxy for remaining Z-key phase errors. The implementation does not prove that the X outcomes are a classical random sample of those unmeasured Z phase-error indicators. Therefore this value is not a quantum security bound and cannot feed a certified key-length claim. Finite-key BB84 work derives such bounds within a protocol-specific quantum argument and combines them with smooth-entropy and privacy-amplification terms. [Tomamichel et al., finite-key BB84 analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC3274703/)

The educational budget uses binary entropy

\[
h_2(p)=-p\log_2 p-(1-p)\log_2(1-p)
\]

and calculates approximately

\[
\lfloor n(1-h_2(q_{phase}))\rfloor-\lceil f_{EC}n h_2(q_{bit})\rceil-r
\]

where n is the remaining Z string length, f_EC an assumed efficiency, and r a fixed illustrative reserve. The entropy function is correct; the formula’s inputs and omitted finite-key proof terms make the output only an educational budget. A negative value is retained and marked non-positive; it is not silently clamped into a key length.

## Error correction and hashing

The Cascade-inspired implementation searches blocks with parity mismatches and performs backtracking. Parity queries count parity comparisons in the implementation; they are not a proven leakage formula. The simulator locally compares Alice and Bob’s strings after correction and aborts the later demonstration if errors remain.

The Toeplitz matrix is m by n and requires n+m-1 seed bits. Its seed is sampled with `secrets` by default; explicit seeded mode is available only for repeatable educational simulations. The fixed seed is returned to both parties. The output length is not derived from conditional min-entropy or a privacy-amplification security parameter, so matching outputs demonstrate agreement only. SHA-256 remains a standalone hash example.

## Security statement

No composable finite-key security claim is made. The simulator omits authenticated classical communication, a formal correctness-verification budget, a proof-backed phase-error estimate, smooth-min-entropy lower bound, and a complete secrecy-parameter allocation. The scientific scope is an educational circuit and post-processing demonstration.
