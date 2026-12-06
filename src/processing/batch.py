"""Batch processing helpers used by the API and benchmark."""
from typing import Iterable, Dict
from src.detection.safety_detector import analyze_transcript


def analyze_batch(items: Iterable[Dict]):
    results = []
    for item in items:
        result = analyze_transcript(item.get("transcript", ""))
        results.append({**item, **result})
    return results
