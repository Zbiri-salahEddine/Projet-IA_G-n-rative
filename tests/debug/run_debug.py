import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from tests.unit.test_engine import TestSemanticEngine


try:
    test_case = TestSemanticEngine()
    test_case.setUp()
    test_case.test_analyze_structure()
    print("SUCCESS: test_analyze_structure passed.")
    test_case.tearDown()
except Exception as exc:
    print(f"FAILURE: {exc}")
    import traceback

    traceback.print_exc()

try:
    test_case = TestSemanticEngine()
    test_case.setUp()
    test_case.test_encode_empty()
    print("SUCCESS: test_encode_empty passed.")
    test_case.tearDown()
except Exception as exc:
    print(f"FAILURE: {exc}")
