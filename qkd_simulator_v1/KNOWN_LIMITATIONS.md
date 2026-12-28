# Known Limitations

- This is an educational software simulator, not production QKD equipment.
- The X-basis-to-Z-key phase-error value is a Serfling-style **proxy**, not a validated quantum phase-error bound.
- The entropy/key-budget calculation is illustrative and cannot certify a secure key length.
- Educational Toeplitz output length is user-selected; it is not derived from Eve’s conditional entropy.
- Full authenticated classical communication, composable correctness/secrecy accounting, and physical side channels are not modeled.
- Reconciliation parity-query counts are educational transcript counters, not a proven information-leakage theorem.
- Seeded simulation mode is for repeatability and must not be used as secure randomness.
- The configured noise model is one end-to-end channel application after Eve’s resend; it is not a segmented channel model with a physically located interceptor.
- Cascade-inspired reconciliation is probabilistic and can leave residual errors for some error patterns/permutations. The connected pipeline detects that condition and stops before hashing.
- The dashboard’s default four-scenario run is a local simulator workload; runtime increases with qubit count and scenario count.
