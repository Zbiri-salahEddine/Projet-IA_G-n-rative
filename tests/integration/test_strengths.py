#!/usr/bin/env python
"""Check that engine.analyze() returns strengths."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.engine import SemanticEngine


print("[TEST] Verification de engine.analyze()...")
engine = SemanticEngine()
test_result = engine.analyze(["data analysis", "python programming", "statistics"])

print("\n[KEYS] Cles du resultat:")
for key in test_result.keys():
    print(f"  - {key}")

print("\n[STRENGTHS] Contenu de strengths:")
if "strengths" in test_result:
    print(f"  Count: {len(test_result['strengths'])}")
    if test_result["strengths"]:
        print(f"  First: {test_result['strengths'][0]}")
        print("  [OK] strengths existe et contient des donnees!")
else:
    print("  [ERROR] strengths NON trouvee!")
    raise SystemExit(1)

print("\n[OK] Test passe!")
