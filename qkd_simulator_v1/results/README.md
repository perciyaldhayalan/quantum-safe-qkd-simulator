# Experiment results

`repeat_validation.csv`, `validation_summary.csv`, and `experiment_report.md` are historical three-run observations transcribed from screenshots. They were not overwritten or presented as reproducible output.

`generated/validation_20261210T043528Z.csv` and the matching JSON were created by `run_experiments.py` using 128 qubits, two repeats, base seed 20261210, 20% Z sampling, and the declared one-channel noise convention. The JSON records per-run configuration and the scientific scope. Rerunning the same settings in a different output directory produced a byte-identical CSV. The two repeats are a reproducibility demonstration, not enough to support inferential research claims.

Recreate a fresh artifact from the project directory:

```powershell
python run_experiments.py --qubits 128 --runs 2 --seed 20261210
```
