# BB84 Statistical Validation Report

## Experiment Configuration

- Date: 28 December 2026
- Independent runs: 10
- Transmitted qubits per scenario per run: 10,000
- Experimental conditions: 4
- Z-basis sampling fraction: 30%
- Statistical epsilon setting: 1e-6

## Results

| Condition | Z-basis QBER | X-basis QBER |
|---|---:|---:|
| Ideal | 0.00 ± 0.00% | 0.00 ± 0.00% |
| Noise only | 2.11 ± 0.17% | 1.01 ± 0.20% |
| Eve only | 24.96 ± 0.85% | 24.82 ± 0.91% |
| Eve + Noise | 25.60 ± 0.84% | 25.66 ± 0.80% |

Results are reported as mean ± population standard deviation.

## Scientific Interpretation

The ideal channel produced zero observed errors across all ten runs.
The noise-only condition introduced relatively low error rates.

The Eve-only condition produced mean QBER values close to the
theoretical 25% expectation for idealised BB84 intercept-resend
eavesdropping.

## Statistical Visualisation

![QBER statistical validation](qber_statistical_validation.png)

## Experimental Data

- [Individual experimental runs](qber_10_runs.csv)
- [Calculated statistical summary](qber_statistics.csv)

The CSV statistics are calculated from rounded terminal readings.

## Automated Testing

- Framework: pytest 9.2.0
- Python: 3.11.9
- Tests passed: 28
- Tests failed: 0
- Execution time: 3.41 seconds

## Limitations

This project is an educational quantum communication simulator.
The educational key budget was negative even under ideal conditions.

The results do not establish a positive secure-key length or
constitute a complete finite-key security proof.

## Conclusion

The observed results support agreement with the expected error-rate
behaviour of idealised BB84 under simulated intercept-resend
eavesdropping.
