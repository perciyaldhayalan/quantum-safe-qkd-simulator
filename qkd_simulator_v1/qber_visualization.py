
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

# Actual results from the BB84 experiment
experiments = [
    "Ideal",
    "Noise Only",
    "Eve Only",
    "Eve + Noise"
]

z_qber = [0.00, 1.24, 24.38, 29.75]
x_qber = [0.00, 0.73, 19.41, 24.54]

x = np.arange(len(experiments))
width = 0.34

fig, ax = plt.subplots(figsize=(10, 6))

bars_z = ax.bar(
    x - width / 2,
    z_qber,
    width,
    label="Z-basis QBER",
    color="#2563eb"
)

bars_x = ax.bar(
    x + width / 2,
    x_qber,
    width,
    label="X-basis QBER",
    color="#f59e0b"
)

ax.axhline(
    y=25,
    color="#dc2626",
    linestyle="--",
    linewidth=1.5,
    label="Ideal intercept-resend expectation (25%)"
)

ax.bar_label(bars_z, fmt="%.2f%%", padding=3)
ax.bar_label(bars_x, fmt="%.2f%%", padding=3)

ax.set_title(
    "BB84 Quantum Key Distribution - QBER Analysis",
    fontsize=14,
    fontweight="bold"
)

ax.set_xlabel("Experimental Scenario")
ax.set_ylabel("Quantum Bit Error Rate (%)")
ax.set_xticks(x)
ax.set_xticklabels(experiments)
ax.set_ylim(0, 35)
ax.legend()
ax.grid(axis="y", alpha=0.2)
ax.set_axisbelow(True)

fig.text(
    0.5,
    0.02,
    "Single experimental run | 1,000 transmitted bits",
    ha="center",
    fontsize=9
)

fig.tight_layout(rect=[0, 0.05, 1, 1])

output_dir = Path("results")
output_dir.mkdir(exist_ok=True)

fig.savefig(
    output_dir / "qber_comparison.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()
