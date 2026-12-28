
from pathlib import Path
import csv
import numpy as np
import matplotlib.pyplot as plt

conditions = [
    "Ideal",
    "Noise Only",
    "Eve Only",
    "Eve + Noise"
]

# Measured QBER values from ten independent runs.
z_data = np.array([
    [0, 1.96, 25.35, 26.23],
    [0, 2.21, 23.37, 23.81],
    [0, 2.37, 24.13, 25.79],
    [0, 2.03, 24.41, 26.88],
    [0, 1.93, 24.98, 25.41],
    [0, 1.91, 24.86, 25.64],
    [0, 1.94, 26.25, 24.55],
    [0, 2.30, 25.63, 25.59],
    [0, 2.29, 24.51, 26.40],
    [0, 2.13, 26.09, 25.66]
])

x_data = np.array([
    [0, 0.92, 25.55, 26.50],
    [0, 1.02, 23.92, 24.57],
    [0, 1.03, 26.48, 26.76],
    [0, 0.92, 25.28, 26.36],
    [0, 1.38, 25.49, 25.08],
    [0, 0.76, 23.88, 26.20],
    [0, 0.90, 23.66, 24.40],
    [0, 1.40, 23.94, 25.18],
    [0, 0.82, 25.49, 25.37],
    [0, 0.98, 24.54, 26.18]
])

# Calculate population mean and standard deviation.
z_mean = np.mean(z_data, axis=0)
x_mean = np.mean(x_data, axis=0)

z_std = np.std(z_data, axis=0, ddof=0)
x_std = np.std(x_data, axis=0, ddof=0)

output_dir = Path(__file__).resolve().parent / "results"
output_dir.mkdir(exist_ok=True)

# Export individual experimental results.
with open(output_dir / "qber_10_runs.csv",
          "w", newline="") as file:

    writer = csv.writer(file)

    writer.writerow([
        "Run",
        "Condition",
        "Z_QBER_Percent",
        "X_QBER_Percent"
    ])

    for run in range(10):
        for i, condition in enumerate(conditions):
            writer.writerow([
                run + 1,
                condition,
                z_data[run, i],
                x_data[run, i]
            ])

# Export statistical summary.
with open(output_dir / "qber_statistics.csv",
          "w", newline="") as file:

    writer = csv.writer(file)

    writer.writerow([
        "Condition",
        "Z_Mean",
        "Z_Population_SD",
        "X_Mean",
        "X_Population_SD"
    ])

    for i, condition in enumerate(conditions):
        writer.writerow([
            condition,
            round(z_mean[i], 4),
            round(z_std[i], 4),
            round(x_mean[i], 4),
            round(x_std[i], 4)
        ])

# Generate scientific error-bar chart.
positions = np.arange(len(conditions))
width = 0.34

fig, ax = plt.subplots(figsize=(11, 7))

ax.bar(
    positions - width / 2,
    z_mean,
    width,
    yerr=z_std,
    capsize=5,
    color="#2563eb",
    label="Z-basis"
)

ax.bar(
    positions + width / 2,
    x_mean,
    width,
    yerr=x_std,
    capsize=5,
    color="#f59e0b",
    label="X-basis"
)

ax.axhline(
    y=25,
    color="#dc2626",
    linestyle="--",
    label="Ideal intercept-resend expectation (25%)"
)

ax.set_title(
    "BB84 Statistical Validation",
    fontsize=16,
    fontweight="bold"
)

ax.set_ylabel("Mean QBER (%)")
ax.set_xlabel("Experimental Condition")
ax.set_xticks(positions)
ax.set_xticklabels(conditions)
ax.set_ylim(0, 32)
ax.legend()
ax.grid(axis="y", alpha=0.2)
ax.set_axisbelow(True)

fig.text(
    0.5,
    0.02,
    "10 independent runs | 10,000 qubits per scenario per run"
    " | Error bars: population SD",
    ha="center",
    fontsize=9
)

fig.tight_layout(rect=[0, 0.05, 1, 1])

fig.savefig(
    output_dir / "qber_statistical_validation.png",
    dpi=300,
    bbox_inches="tight"
)

print("Statistical analysis completed.")
print(f"Results saved in: {output_dir}")

plt.show()
