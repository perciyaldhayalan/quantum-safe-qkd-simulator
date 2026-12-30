"""Compatibility entry point for the ten-run validation."""
import sys
from study import main

if __name__ == "__main__":
    sys.argv.append("--research")
    main()
