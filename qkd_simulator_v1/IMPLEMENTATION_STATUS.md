# Implementation Status

Baseline statuses are retained conceptually below with the completion state after implementation.

| Feature | Current status | Evidence / limits |
|---|---|---|
| BB84 preparation, measurement, sifting | COMPLETE AND VERIFIED for educational simulation | Qiskit states, matching basis tests, ideal run; no authenticated protocol |
| Intercept-resend Eve | COMPLETE AND VERIFIED for educational model | Actual measure/resend circuit; seeded test has expected QBER scale |
| Aer bit-flip/depolarizing noise | COMPLETE AND VERIFIED for declared model | Independent basis-rate expectation test; one channel application in all scenarios |
| Z test sampling | COMPLETE AND VERIFIED in seeded simulation mode | Without-replacement sample; seed behavior tested |
| Classical Z error bound | COMPLETE as classical educational estimate | Tested classical finite-population behavior; small-block bounds can be vacuous |
| X-to-Z phase proxy | UNVERIFIED as quantum security bound; labelled educational | No protocol-specific quantum proof is implemented |
| Educational key budget | COMPLETE as illustrative calculation | Connected to pipeline and clearly not a certified key length |
| Hamming reconciliation | COMPLETE as standalone demonstration | Preserved, not used in integrated flow |
| Cascade-inspired reconciliation | PARTIALLY COMPLETE | Connected to pipeline; equality verified, failure detected; algorithm not proven complete |
| SHA-256 example | COMPLETE as hash demonstration | Preserved separately; not claimed as privacy amplification |
| Toeplitz hashing | COMPLETE as educational demonstration | Dimension/input validation and tests; output size not entropy-derived |
| Dashboard | COMPLETE for educational pipeline | AppTest startup, Ideal scenario, table and CSV/JSON download controls pass |
| Experiments/results | PARTIALLY COMPLETE | Seeded runner writes raw CSV/config JSON; old screenshot-transcribed values retained as historical |
| Automated tests | COMPLETE for current educational scope | 27 pytest checks pass |
| Reproducible seed/config flow | COMPLETE for seeded educational runs | Aer, bit/basis selection, Z sample, Cascade, and Toeplitz demo seeded; repeated CSV byte-identical |
| Research-grade composable security | MISSING | No authenticated channel, proof-backed phase bound, composable parameters, or certified key output |
