"""Regenerate all study figures from an exported raw.csv."""
from pathlib import Path
import sys
from study import render

if __name__ == "__main__":
    render(Path(sys.argv[1] if len(sys.argv)>1 else "results/research"))
