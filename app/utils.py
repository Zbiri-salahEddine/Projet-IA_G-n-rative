from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
CACHE_FILE = Path(__file__).resolve().parent / "cache.json"


def load_json(path: Path, default: Any = None) -> Any:
    """Load JSON content from *path* and return *default* if it does not exist."""
    if default is None:
        default = {}
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8") as fp:
        return json.load(fp)


def save_json(path: Path, payload: Any) -> None:
    """Persist *payload* as JSON to *path* with UTF-8 encoding."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fp:
        json.dump(payload, fp, ensure_ascii=False, indent=2)


def append_json_list(path: Path, item: Dict[str, Any]) -> None:
    """Append a dictionary to a JSON list stored at *path*."""
    data = load_json(path, default=[])
    if not isinstance(data, list):
        data = []
    data.append(item)
    save_json(path, data)


def append_jsonl(path: Path, item: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fp:
        fp.write(json.dumps(item, ensure_ascii=False) + "\n")


def normalize_text(text: str) -> str:
    """Basic whitespace cleanup."""
    return " ".join(text.strip().split())


def sentence_from_likert(skill: str, level: int) -> str:
    """Convert a Likert score to a textual statement for embedding."""
    return f"My self-assessed level for {skill} is {level} out of 5."


def list_to_sentence(label: str, values: Iterable[str]) -> str:
    values = [v for v in values if v]
    if not values:
        return ""
    joined = ", ".join(values)
    return f"{label}: {joined}."


def hash_prompt(prefix: str, prompt: str) -> str:
    digest = hashlib.sha1(prompt.encode("utf-8")).hexdigest()
    return f"{prefix}:{digest}"


class JSONCache:
    """Tiny JSON cache helper backed by ``app/cache.json``."""

    def __init__(self, path: Path = CACHE_FILE):
        self.path = path
        self.data: Dict[str, Any] = load_json(self.path, default={})

    def get(self, key: str) -> Any:
        return self.data.get(key)

    def set(self, key: str, value: Any) -> None:
        self.data[key] = {
            "value": value,
            "timestamp": datetime.utcnow().isoformat(),
        }
        save_json(self.path, self.data)


def ensure_cache_file(path: Path = CACHE_FILE) -> None:
    if not path.exists():
        save_json(path, {})


ensure_cache_file()

