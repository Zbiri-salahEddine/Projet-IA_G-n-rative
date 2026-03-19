#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import socket
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def header(title: str) -> None:
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)


def check_python_version() -> tuple[bool, str]:
    version = sys.version_info
    ok = version.major >= 3 and version.minor >= 9
    detail = f"Python {version.major}.{version.minor}.{version.micro}"
    return ok, detail


def check_files() -> tuple[bool, str]:
    required_files = [
        "requirements.txt",
        "api.py",
        "run_both.py",
        "app/main.py",
        "app/engine.py",
        "app/genai.py",
        "app/utils.py",
        "data/competencies.json",
        "data/job_profiles.json",
    ]
    missing = [path for path in required_files if not (ROOT / path).exists()]
    if missing:
        return False, f"Missing: {', '.join(missing)}"
    return True, "All critical files are present"


def check_packages() -> tuple[bool, str]:
    packages = {
        "streamlit": "streamlit",
        "fastapi": "fastapi",
        "uvicorn": "uvicorn",
        "pydantic": "pydantic",
        "sentence_transformers": "sentence_transformers",
        "pandas": "pandas",
        "numpy": "numpy",
        "plotly": "plotly",
        "requests": "requests",
    }
    missing = [
        display_name
        for module_name, display_name in packages.items()
        if importlib.util.find_spec(module_name) is None
    ]
    if missing:
        return False, f"Missing packages: {', '.join(missing)}"
    return True, "All required packages are installed"


def check_imports() -> tuple[bool, str]:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))

    try:
        from app.engine import SemanticEngine  # noqa: F401
        from app.genai import GenAIClient  # noqa: F401
        from fastapi import FastAPI  # noqa: F401
        import uvicorn  # noqa: F401
        from sentence_transformers import SentenceTransformer  # noqa: F401
    except ImportError as exc:
        return False, f"Import error: {exc}"
    return True, "Critical imports succeeded"


def check_json_data() -> tuple[bool, str]:
    data_files = [
        ROOT / "data" / "competencies.json",
        ROOT / "data" / "job_profiles.json",
    ]

    try:
        for file_path in data_files:
            with file_path.open("r", encoding="utf-8") as handle:
                json.load(handle)
    except Exception as exc:
        return False, f"Invalid JSON data: {exc}"
    return True, "Core JSON files are valid"


def check_ports() -> tuple[bool, str]:
    ports = {
        8000: "FastAPI",
        8501: "Streamlit",
    }
    busy = []
    for port, service in ports.items():
        socket_client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            if socket_client.connect_ex(("127.0.0.1", port)) == 0:
                busy.append(f"{service} (: {port})")
        finally:
            socket_client.close()

    if busy:
        return True, f"Ports already used: {', '.join(busy)}"
    return True, "Ports 8000 and 8501 are available"


def check_environment() -> tuple[bool, str]:
    if os.getenv("GOOGLE_API_KEY") or os.getenv("GENAI_API_KEY"):
        return True, "GenAI credentials detected"
    return True, "GenAI credentials missing: fallback mode will be used"


def check_disk_space() -> tuple[bool, str]:
    try:
        usage = shutil.disk_usage(ROOT)
        free_gb = usage.free / (1024 ** 3)
        return free_gb > 1, f"{free_gb:.1f} GB free"
    except Exception as exc:
        return True, f"Disk check skipped: {exc}"


def main() -> int:
    checks = [
        ("Python version", check_python_version),
        ("Critical files", check_files),
        ("Packages", check_packages),
        ("Imports", check_imports),
        ("JSON data", check_json_data),
        ("Ports", check_ports),
        ("Environment", check_environment),
        ("Disk space", check_disk_space),
    ]

    header("AISCA Health Check")
    results: list[bool] = []

    for label, check in checks:
        ok, detail = check()
        results.append(ok)
        status = "OK" if ok else "FAIL"
        print(f"[{status}] {label}: {detail}")

    passed = sum(results)
    total = len(results)
    header("Summary")
    print(f"Checks passed: {passed}/{total}")

    if passed == total:
        print("Project is ready to start.")
        print("Run: python run_both.py")
        return 0

    print("Some checks failed. Review the details above before the demo.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
