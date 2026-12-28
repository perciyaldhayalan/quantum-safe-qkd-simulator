# Existing Test Evidence

## Evidence present before completion work

- `results/repeat_validation.csv` contains 12 scenario observations from three reported runs at 5,000 transmitted qubits and 20% Z sampling.
- `results/validation_summary.csv` summarizes those observations.
- `results/experiment_report.md` says the values were transcribed from screenshots supplied during the prior test session. They cannot be regenerated exactly from the included artifacts.
- `statistical_validation_10_runs.py` describes ten runs at 10,000 qubits and 30% Z sampling, but does not write the historical CSV files.
- The saved empirical values are demonstrations, not security proofs or a broad validation campaign.

## Checks performed for this baseline

| Check | Result |
|---|---|
| Compile all 24 integrated Python source files in memory | Passed |
| Dependency consistency (`pip check`) | Passed; stale `~ip-24.0.dist-info` warning |
| Ideal BB84 smoke, 2,000 transmitted qubits | 0% observed Z and X QBER |
| Intercept-resend smoke, 2,000 transmitted qubits | 26.85% observed Z QBER |
| Automated test suite | None existed; pytest not installed |
| Dashboard launch | Not performed |
| Error correction / Toeplitz integrated test | Not performed |

The smoke runs above are the only execution results claimed as freshly observed in this audit. Historical CSV values are not reclassified as current tests.
