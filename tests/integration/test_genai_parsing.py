import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.genai import GenAIClient


def test_parsing():
    client = GenAIClient()

    clean_json = '{"results": ["A", "B"]}'
    res = client._parse_json_list(clean_json, 2)
    assert res == ["A", "B"], f"Clean JSON failed: {res}"
    print("Clean JSON passed.")

    markdown_json = '```json\n{"results": ["C", "D"]}\n```'
    res = client._parse_json_list(markdown_json, 2)
    assert res == ["C", "D"], f"Markdown JSON failed: {res}"
    print("Markdown JSON passed.")


if __name__ == "__main__":
    test_parsing()
