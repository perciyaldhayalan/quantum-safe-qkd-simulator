# BB84 QKD Simulator — Repeat Validation Report

## Purpose
This report records three repeated runs of the integrated BB84-style simulator at 5,000 transmitted qubits per run, using the dashboard settings reported during testing.

## Settings
- Transmitted qubits: 5,000
- Z-basis test-sample fraction: 0.20
- Depolarizing probability: 0.02
- Bit-flip probability: 0.01
- Scenarios: Ideal, Noise only, Eve only, Eve + noise
- Repeated runs: 3

## Results

Mean and population standard deviation (SD) across the three runs. SD is expressed in percentage points (pp).

| Scenario | Mean Z QBER (%) | SD Z QBER (pp) | Mean X observed error (%) | SD X error (pp) |
|---|---:|---:|---:|---:|
| Ideal | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| Noise only | 1.7727 | 0.3415 | 1.0359 | 0.0788 |
| Eve only | 24.5017 | 0.7004 | 25.9286 | 1.0331 |
| Eve + noise | 26.8826 | 0.3468 | 27.0101 | 0.3926 |

## Interpretation
- The ideal-channel runs produced zero observed Z- and X-basis errors.
- The noise-only runs produced comparatively low error rates.
- The Eve-only runs produced Z-basis QBER near 25%, consistent with the expected intercept–resend signature in a BB84-style simulation.
- The Eve-plus-noise runs also produced elevated error rates.

The repeated runs therefore demonstrate that the simulator distinguishes the ideal, noise-only, and intercept–resend scenarios under the tested settings. Random variation between runs is expected.

## Important scope and limitations
This is an empirical validation of simulated error behaviour, not a formal proof of BB84 security. The displayed phase-error upper value is an educational proxy and must not be described as a composable quantum-security bound. The simulator does not certify or generate a cryptographically secure key. The three repeats are a small demonstration sample, not a comprehensive statistical study.

## Files
- `repeat_validation.csv`: all 12 scenario observations from the three runs.
- `validation_summary.csv`: mean and population SD summary by scenario.

## Reproducibility note
The raw values in the CSV were transcribed from the three result screenshots supplied during the test session. Retain the simulator settings when comparing future runs.
