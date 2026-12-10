# File Inventory

The supported integrated project lives in this directory. Root-level Python files are preserved introductory/standalone copies; do not edit both copies as if they were the application.

| File/group | Purpose | Baseline connection |
|---|---|---|
| `app.py` | Streamlit interface | Calls the integrated simulator; no reconciliation/PA at baseline |
| `main_qkd.py` | Qiskit/Aer state preparation, measurement, Eve, channel noise, basis split, QBER, sampling | Core simulation library and CLI demo; now accepts seeded simulator/sampling mode |
| `qkd_pipeline.py` | Shared connected simulation and post-processing pipeline | Used by dashboard and experiment runner |
| `bb84_single_qubit.py`, `first_quantum_circuit.py` | Introductory single-qubit circuit demonstrations | Standalone |
| `bb84_qkd.py`, `bb84_eve.py` | Earlier monolithic BB84 and Eve examples | Standalone; separate from app |
| `noise_channel.py`, `noise_validation.py` | Standalone noise examples and comparisons | Not imported by app |
| `parameter_estimation.py`, `phase_error_estimation.py`, `finite_key_parameter_estimation.py` | Classical sampling and educational phase proxy | Separate demonstrations/helpers |
| `finite_key_secret_key.py`, `secret_key_estimation.py` | Educational entropy/key-budget models | Not certified; separate from app at baseline |
| `error_correction.py` | Hamming correction example | Synthetic demo; top-level example code |
| `cascade_error_correction.py`, `cascade_error_correction_v2.py` | Cascade-inspired reconciliation | Standalone; v2 existed untracked at baseline |
| `privacy_amplification.py` | SHA-256 hash demonstration | Imports/runs an independent error-correction example |
| `toeplitz_privacy_amplification.py` | Toeplitz universal-hash demonstration | Separate from app |
| `run_experiments.py` | Seeded four-scenario raw results and metadata writer | Writes timestamped CSV and JSON under `results/generated/` |
| `scaling_experiment.py`, `integrated_finite_key_scaling.py`, `z_sampling_30_percent_experiment.py`, `sampling_fraction_comparison.py`, `nested_sampling_comparison_v2.py`, `statistical_validation_10_runs.py` | Exploratory experiment scripts | Mostly print output; not a consolidated artifact writer |
| `results/experiment_report.md` | Notes about prior three-run validation | Values manually transcribed from screenshots |
| `results/repeat_validation.csv`, `results/validation_summary.csv` | Historical observations | No executable provenance in the files |
| `README.md`, `requirements.txt`, `.gitignore` | Project documentation, dependencies, ignores | Integrated project config |
| `requirements-dev.txt`, `pytest.ini`, `tests/` | Test environment and automated tests | 26 tests currently pass |
| `docs/architecture.md` | Mermaid architecture and protocol diagrams | Current educational pipeline |
| `PROJECT_BASELINE.md`, `PROJECT_ROADMAP.md`, `PROJECT_COMPLETION_TRACKER.md`, `IMPLEMENTATION_STATUS.md`, `EXISTING_TEST_EVIDENCE.md`, `TEST_REPORT.md`, `SCIENTIFIC_VALIDATION.md`, `KNOWN_LIMITATIONS.md`, `CHANGELOG.md` | Audit and project completion records | Updated during this completion work |

Other subdirectories: `results/`, `docs/`, `tests/`. The baseline had no tests, package metadata, architecture diagrams, or JSON experiment configuration. `QKD_project_review.zip` is an untracked archive at repository root and is preserved but not treated as the live source tree.
