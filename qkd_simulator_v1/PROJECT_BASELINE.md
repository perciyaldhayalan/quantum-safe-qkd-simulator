# Project Baseline

## Snapshot

- Repository: `D:\Quantum_Safe_Simulator`
- Integrated application: `qkd_simulator_v1/`
- Baseline commit: `0b84df9` (`Fix README installation and usage instructions`)
- Working branch at start: `main`
- Recovery branch created before implementation: `codex/project-completion-baseline`
- Pre-existing untracked files preserved: `QKD_project_review.zip`, `qkd_simulator_v1/cascade_error_correction_v2.py`
- Tracked source trees: a root-level collection of introductory/standalone modules and the integrated `qkd_simulator_v1` project. Twenty-two matching Python files were identical at baseline.

## Baseline capabilities

The integrated project implements BB84 state preparation and measurement in Qiskit, intercept-resend Eve, Aer gate noise, basis sifting, QBER, Z sampling, and educational statistical/key-budget estimates. The Streamlit app compares four channel scenarios and exports a CSV. Error correction and privacy amplification exist as separate demonstrations; they are not part of the dashboard data flow at baseline.

## Baseline verification evidence

- Python environment: 3.11.9; Qiskit 2.6.2; Qiskit Aer 0.18.4; Streamlit 1.67.0; Pandas 3.1.1.
- `pip check`: no broken requirements; environment emitted a stale `~ip-24.0.dist-info` warning.
- All 24 project Python files compiled in memory.
- A 2,000-qubit ideal smoke run observed 0% Z and X QBER.
- A 2,000-qubit intercept-resend smoke run observed 26.85% Z QBER.
- Saved three-run CSVs are historical observations transcribed from screenshots, not reproducible outputs produced by the checked-in 10-run script.
- No automated project test suite existed; pytest was not installed at baseline.

## Scientific scope

This is an educational BB84 simulator. The X-to-Z phase-error estimate and key budget are not a protocol-specific composable finite-key proof. The simulator does not model authenticated public communication, a complete information-reconciliation transcript, composable correctness/secrecy, or production key generation. Those limits are preserved and made explicit.

## Baseline risks

1. Eve-enabled paths applied the configured Aer noise before Eve and after Eve, while noise-only applied it once.
2. The classical Serfling calculation was also used as an X-to-Z phase-error proxy without a protocol-specific quantum proof.
3. Error correction and hashing were disconnected from the dashboard pipeline.
4. Experiment seeds did not control all random sources or Aer.
