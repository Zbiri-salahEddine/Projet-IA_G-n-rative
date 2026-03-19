"""Example HTTP client for AISCA API."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import requests


@dataclass
class AISCAClient:
    """Small helper client for the AISCA HTTP API."""

    base_url: str = "http://localhost:8000"
    timeout: int = 30

    def health_check(self) -> bool:
        try:
            response = requests.get(f"{self.base_url}/health", timeout=self.timeout)
            return response.status_code == 200
        except requests.RequestException:
            return False

    def get_blocks(self) -> List[Dict[str, Any]]:
        response = requests.get(f"{self.base_url}/blocks", timeout=self.timeout)
        response.raise_for_status()
        return response.json()

    def get_competencies(self, block_id: Optional[str] = None) -> List[Dict[str, Any]]:
        url = f"{self.base_url}/competencies"
        if block_id:
            url = f"{url}/{block_id}"
        response = requests.get(url, timeout=self.timeout)
        response.raise_for_status()
        return response.json()

    def get_job_profiles(self, job_id: Optional[str] = None) -> Dict[str, Any] | List[Dict[str, Any]]:
        url = f"{self.base_url}/job-profiles"
        if job_id:
            url = f"{url}/{job_id}"
        response = requests.get(url, timeout=self.timeout)
        response.raise_for_status()
        return response.json()

    def analyze(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        response = requests.post(
            f"{self.base_url}/analyze",
            json=user_data,
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def semantic_similarity(self, text1: str, text2: str) -> Dict[str, Any]:
        response = requests.post(
            f"{self.base_url}/semantic-similarity",
            json={"text1": text1, "text2": text2},
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def enrich_text(self, text: str, context: Optional[str] = None) -> Dict[str, Any]:
        response = requests.post(
            f"{self.base_url}/enrich",
            json={"text": text, "context": context},
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()


def demo() -> None:
    client = AISCAClient()
    print("=" * 70)
    print("AISCA API CLIENT DEMO")
    print("=" * 70)

    if not client.health_check():
        print("API is not available. Start it first with python run_both.py.")
        return

    print("[1] Health check OK")
    print("[2] Blocks:", len(client.get_blocks()))
    print("[3] Jobs:", len(client.get_job_profiles()))

    payload = {
        "name": "Sophie Martin",
        "experience_years": 4,
        "education": "Master Data Science",
        "sector": "Finance",
        "location": "Lyon",
        "current_role": "Data Analyst",
        "background": "I build dashboards and analytics workflows with Python and SQL.",
        "flagship_project": "I automated KPI reporting and introduced anomaly detection.",
        "learning_goal": "Move toward ML engineering.",
        "tools": ["Python", "SQL", "Power BI"],
        "methodologies": ["Agile / Scrum", "CRISP-DM"],
        "target_roles": ["Data Analyst", "Machine Learning Engineer"],
    }
    analysis = client.analyze(payload)
    print("[4] Coverage score:", f"{analysis['coverage_score'] * 100:.1f}%")
    print("[5] Top job:", analysis["top_matching_jobs"][0]["title"])

    similarity = client.semantic_similarity("python data analysis", "python analytics")
    print("[6] Similarity:", similarity["similarity_score"], similarity["interpretation"])

    enriched = client.enrich_text("python", context="career coaching")
    print("[7] Enrich preview:", enriched["enriched_text"])


if __name__ == "__main__":
    demo()
