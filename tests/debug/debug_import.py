#!/usr/bin/env python
"""Debug script to capture import errors."""
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

print(f"Python: {sys.version}")
print(f"Path: {sys.path}")
print()

try:
    print("Attempting to import api...")
    import api  # noqa: F401

    print("SUCCESS - api imported")
except Exception as exc:
    print("ERROR - Failed to import api")
    print(f"Error type: {type(exc).__name__}")
    print(f"Error message: {exc}")
    print()
    print("Full traceback:")
    traceback.print_exc()
    sys.exit(1)
