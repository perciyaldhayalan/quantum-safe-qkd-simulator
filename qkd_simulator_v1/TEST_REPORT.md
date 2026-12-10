# Test Report

Run from `qkd_simulator_v1` with the development environment installed:

```powershell
python -m pytest
```

## Automated suite

Latest run: **28 passed** (`python -m pytest`, 3.35 seconds).

Coverage includes:

- Seeded bit generation and Qiskit BB84 states measured in matching bases.
- Basis sifting and mismatched-length QBER rejection.
- Aer combined-noise rates compared with independent Pauli-channel expectations.
- Noise input validation and the single-channel Eve convention.
- Intercept-resend QBER in a broad range around the expected 25% signature.
- Classical Serfling output, Cascade reconciliation patterns, invalid input, and a known residual-error case.
- Toeplitz dimensions, a fixed expected output, validation, common Alice/Bob output, and deterministic simulation seed mode.
- Connected pipeline data flow, abort behavior, reconciliation failure behavior, hashing only after successful reconciliation, and invalid configuration.
- Requested-versus-actual Toeplitz lengths, including 128 requested bits capped to 90 input bits, in pipeline results, dashboard rows, and JSON export records.

## Direct integration checks

| Check | Input | Observed result |
|---|---|---|
| Seeded ideal pipeline | 128 qubits, seed 2026, Toeplitz demo length 16 | Completed; 33 Z and 34 X sifted; observed QBER 0%; keys agreed after reconciliation; 16-bit demo outputs agreed |
| Seeded intercept-resend pipeline | 128 qubits, seed 2026 | Observed 24.24% Z and 20.59% X QBER; educational threshold aborted; EC and hashing skipped |
| Aer noise validation | 600 Z and 600 X states; depolarizing 0.02, bit flip 0.01, simulator seed 2026 | Z QBER 1.833%; X QBER 0.833%; theoretical expectations 1.98% and 1.00% |
| Dashboard app test | Streamlit AppTest, 32-qubit Ideal scenario | Startup and execution passed; one result table and CSV/JSON download controls present; no app exceptions |
| Toeplitz length display | Streamlit AppTest, 32-qubit Ideal scenario, requested 128 bits | Table showed 128 requested and 7 actual bits for that run; JSON download label identifies results and configuration |
| Dashboard server health | Headless Streamlit on port 8765 | Server started; `curl http://127.0.0.1:8765/_stcore/health` returned `ok`; server then stopped cleanly |
| Reproducible experiment runner | Four scenarios, 2 repeats, 128 qubits, base seed 20261210 | Created CSV and JSON under `results/generated/`; rerun to temporary output produced byte-identical CSV |
| Cascade exploratory check | 700-bit synthetic keys, 20 independently seeded patterns per QBER 2%, 5%, 10%, 20%, 25%, 30%, 40% | 20/20 reconciled at each tested QBER; this small selected experiment does not prove general correctness |

The default error correction implementation also has a known finite pattern/seed that leaves residual errors. The pipeline checks Alice/Bob equality after reconciliation and reports failure instead of hashing when they do not match. This is why the sample success sweep is evidence of behavior, not a guarantee.

## Not verified

- A full browser-driven/manual interaction was not performed. Streamlit AppTest exercised an Ideal scenario and an actual headless server health check succeeded.
- No formal finite-key security implementation was tested because the project does not claim one.
- No device imperfections, loss, side channels, or coherent-attack models were tested.
- Historical screenshot-transcribed CSVs were retained; they were not treated as regenerated validation.

## Environment/tool warnings observed

- `pip check` passed but pip emitted a warning about a leftover `~ip-24.0.dist-info` directory in the existing virtual environment.
- Streamlit AppTest emitted its standard bare-mode `missing ScriptRunContext` warning; it reported no application exceptions.
- The first health probe using PowerShell `Invoke-WebRequest` raised a local `NullReferenceException`; retrying the same endpoint with `curl.exe` returned `ok`.
