# BB84 Quantum Key Distribution Simulator

An educational Python/Qiskit project exploring BB84 prepare-and-measure quantum key distribution, basis sifting, channel noise, intercept-resend eavesdropping, and statistical experiments.

## Features

- BB84 state preparation and measurement with Qiskit and Qiskit Aer.
- Z- and X-basis separation and QBER calculation.
- Configurable depolarizing and bit-flip channel noise.
- Four comparison scenarios: ideal, noise only, Eve only, and Eve plus noise.
- Streamlit dashboard with adjustable simulation parameters, comparison chart, and CSV export.
- Supporting scripts for error-correction demonstrations, Toeplitz hashing, sampling comparisons, and repeated-run statistical analysis.

## Setup (Windows PowerShell)

```powershell
cd D:\Quantum_Safe_Simulator
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, run this once in the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Run the dashboard

```powershell
streamlit run app.py
```

Streamlit will print a local address, usually `http://localhost:8501`, which you can open in your browser.

## Run the original command-line simulation

```powershell
python main_qkd.py
```

## Project structure

- `app.py` — Streamlit interface for the four-scenario comparison.
- `main_qkd.py` — Qiskit simulation and basis/QBER/educational parameter-estimation logic.
- `finite_key_parameter_estimation.py`, `phase_error_estimation.py` — educational statistical estimation experiments.
- `finite_key_secret_key.py`, `secret_key_estimation.py` — illustrative key-budget calculations.
- `cascade_error_correction.py`, `error_correction.py` — educational reconciliation demonstrations.
- `toeplitz_privacy_amplification.py`, `privacy_amplification.py` — hashing demonstrations.
- Other scripts — scaling, sampling-fraction, noise, and repeated-run experiments.

## Important scientific limitations

This is a learning and research-demonstration project, not a production QKD implementation. The X-basis-to-Z-key phase-error calculation in the current experiment scripts is an educational proxy and is **not** a rigorous quantum-security proof. The key-budget calculations are illustrative and must not be described as certified secure key lengths. The project does not yet implement a composable finite-key security proof, authenticated classical communication, or a complete production-grade Cascade protocol.

The `privacy_amplification.py` SHA-256 demonstration is a pedagogical hash example, not a substitute for a security-proof-driven privacy-amplification procedure. The Toeplitz module is a separate demonstration and is not yet wired into the main simulation pipeline.

## Reproducibility

The current simulator uses cryptographically strong random-bit generation for Alice's bits and sampling, and Python's random module in some standalone experiments. Exact results can therefore vary between runs. Record the settings and run outputs when reporting experiments.

## Suggested next improvements

1. Add automated unit tests for QBER, sampling, Toeplitz hashing, and validation of parameter ranges.
2. Separate simulation logic from printing and UI code.
3. Add seeded, reproducible experiment mode alongside secure random mode.
4. Validate the channel model and circuit behavior against independently calculated expectations.
5. Replace educational phase-error estimates with a properly sourced and implemented finite-key security analysis before making security claims.
