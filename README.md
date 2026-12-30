# BB84 quantum key distribution simulator

**Perciyal D · MSc Physics**
A Qiskit Aer simulation of how basis choice, channel errors and finite samples affect BB84 measurements. The project compares measured error rates with predictions for a specified single-qubit channel. All observations are simulated. No quantum hardware or credentials are required.

[Learning guide](docs/PROJECT_EXPLANATION.md) · [Research report](qkd_simulator_v1/results/research/report.md) · [Changelog](CHANGELOG.md)

## Run on Windows

Use 64-bit Python 3.11. From a checkout of this revision, run the following in PowerShell. The explicit interpreter path avoids activation scripts.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r qkd_simulator_v1\requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m streamlit run qkd_simulator_v1\app.py
```

Select scenarios and click **Run selected scenarios**. Expand rows for sampling, budget, reconciliation and demonstration hash details. Download CSV for a table or JSON for full settings. Stop the server with Ctrl+C. For runtime dependencies alone, use the root requirements.txt.

## Reproduce the experiments

From the repository root in PowerShell, run

```powershell
.\.venv\Scripts\python.exe -m coverage run -m pytest
.\.venv\Scripts\python.exe -m coverage report -m
.\.venv\Scripts\python.exe -m ruff check --select E9,F qkd_simulator_v1
Set-Location qkd_simulator_v1
..\.venv\Scripts\python.exe run_experiments.py --runs 2 --qubits 256 --seed 20261229
$run = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
..\.venv\Scripts\python.exe study.py --output "results/smoke/$run"
..\.venv\Scripts\python.exe study.py --research --seed 20261229 --output "results/repeat/$run"
..\.venv\Scripts\python.exe study.py --render-only --output "results/repeat/$run"
```

The short runner writes timestamped CSV and JSON under results/generated. The smoke study uses three runs and a nominal 512 signals. The full study uses ten runs per setting with a nominal 10,000 signals. Each study writes raw.csv, summary.csv, eight figures and report.md. Rendering reads only the raw table. Choose a fresh output directory to preserve earlier runs. The default output directories are `results/smoke` and `results/repeat`. A new simulation refuses to replace an existing raw.csv. Use `--render-only` to rebuild the summary, figures and report from that file. The original evidence lives in `results/research`.

## What the simulator measures

Alice encodes a random bit in Z or X. Bob independently chooses a measurement basis. They sift by matching basis, keeping about half the signals. Quantum bit error rate (QBER) is the fraction of unequal bits among matches in a given basis, reported as a percentage.

The integrated code lives in [qkd_simulator_v1](qkd_simulator_v1/). The dashboard and study call [run_pipeline](qkd_simulator_v1/qkd_pipeline.py), which uses [single-qubit circuits](qkd_simulator_v1/main_qkd.py) and classical post-processing. The grouped path runs identical circuits as repeated stabilizer shots and restores transmission order. Each study record has a base seed spaced 64 apart, with separate offsets for choices, sampling and measurements. Grouped Aer jobs reserve disjoint ranges of 2²⁴ shot seeds. The dashboard reuses the chosen base seed across scenarios for paired comparisons. Reproduction depends on package versions and execution mode.

One channel acts before Bob measures, after any noiseless intermediate measurement and resend. Depolarisation d mixes in a maximally mixed state. Independent X and Z flips have probabilities b and p. Matched Z and X error fractions without interception are d/2 + (1−d)b and d/2 + (1−d)p respectively. For each rate q, random-basis interception with probability e gives e/4 + (1−e/2)q. The [derivation and exercises](docs/PROJECT_EXPLANATION.md) explain the model.

## Measured results

The new four-scenario comparison used 400,000 transmissions in total, seed 20261229, 20% Z disclosure and epsilon 10⁻⁶. Noisy scenarios used d = 0.02, b = 0.01 and p = 0. Interception was either absent or complete. Entries are mean full sifted QBER ± one standard error across ten runs, in percent.

| Scenario | Z measured | Z expected | X measured | X expected |
|---|---:|---:|---:|---:|
| Ideal | 0 ± 0 | 0 | 0 ± 0 | 0 |
| Noise | 2.093 ± 0.064 | 1.980 | 0.960 ± 0.055 | 1.000 |
| Interception | 24.888 ± 0.260 | 25.000 | 24.800 ± 0.233 | 25.000 |
| Both | 25.954 ± 0.323 | 25.990 | 25.279 ± 0.223 | 25.500 |

![Sifted error rates by basis with standard errors](qkd_simulator_v1/results/research/comparison.png)

Including sweeps, the [raw table](qkd_simulator_v1/results/research/raw.csv) contains 290 records and 2,775,000 transmissions. At 50% interception the separate sweep gave 12.094% Z and 12.481% X against 12.5%. The [summary](qkd_simulator_v1/results/research/summary.csv) gives unweighted run means, population SD (divisor n), sample SD (n−1), SE (sample SD divided by √n) and deviations from theory. Approximate two-sided 95% Student intervals assume independent, approximately normal run means and appear only for at least ten runs with nonzero dispersion. Treat them cautiously for discrete or skewed outcomes. They are pointwise and do not certify security. The dashboard instead uses Wilson intervals for within-run binary observations.

The [historical ten-run dataset](qkd_simulator_v1/results/qber_10_runs.csv) remains separate. Its reported interception means were 24.958% and 24.823%. The [older project notes](qkd_simulator_v1/README.md) index previous plans and evidence. [Legacy scripts](legacy/) preserve the original root files.

## Interpretation and limits

Public Z tests are removed from the candidate. All X matches serve as tests. The classical Serfling estimate uses sampling without replacement. The X-derived phase estimate is a proxy. With noisy channels and 2,500, 5,000 and 10,000 transmissions, mean illustrative budgets were −396.3, −465.7 and −382.1 bits. None supports a positive length. With ideal transmission and 10,000 signals, changing disclosure from 10% to 40% changed the mean budget from −479.0 to −73.8 bits.

High observed test rates stop post-processing. Cascade-inspired reconciliation compares shuffled block parities and checks residual errors directly. Its parity count is an educational diagnostic. Only equal candidates can enter the optional Toeplitz demo. The user-selected hash length is independent of the budget. Neither equality nor hashing establishes secrecy.

The simulation omits optical loss, detector behaviour, authenticated classical communication, rigorous transcript leakage accounting and a composable finite-key proof. Never use its output as a cryptographic key. Future work could model loss and detection and validate confidence interval coverage over repeated studies.

## Validation

The original 28 tests passed before changes. Windows Python 3.11.9 passed 46 tests after changes, including a Streamlit AppTest run of all four scenarios and invalid seed handling. Statement coverage was 31% across the integrated folder including standalone examples, 92% for the pipeline and 95% for the dashboard. GitHub Actions targets Python 3.11 and 3.12. Remote checks are pending. Research runs stay outside CI.

### Reproduction check

On 30 December 2026 the same seed reproduced both CSVs, the Markdown report and all eight plots byte for byte on Windows. This checks reproducibility with the same random inputs. It adds no independent statistical observations. The test suite also recomputes error percentages from counts, checks sample removal and compares the published summary with the raw data.

After the PowerShell commands above, run this from `qkd_simulator_v1` to compare your files.

```powershell
Get-ChildItem results/research -File | ForEach-Object {
    $copy = Join-Path "results/repeat/$run" $_.Name
    if ((Get-FileHash $_.FullName).Hash -ne (Get-FileHash $copy -ErrorAction Stop).Hash) {
        Write-Warning "Different bytes in $copy"
    }
}
```

Text line endings, rendering libraries and fonts can change file hashes across machines. Inspect numerical differences in the CSVs separately from changes in presentation.

## Reading

- C. H. Bennett and G. Brassard, [Quantum cryptography: Public key distribution and coin tossing](https://arxiv.org/abs/2003.06557).
- R. Bardenet and O.-A. Maillard, [Concentration inequalities for sampling without replacement](https://arxiv.org/abs/1309.4029).
- M. Tomamichel, C. C. W. Lim, N. Gisin and R. Renner, [Tight Finite-Key Analysis for Quantum Cryptography](https://arxiv.org/abs/1103.4130).
