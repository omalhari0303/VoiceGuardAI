"""Synthetic detector throughput benchmark; not a production capacity certification."""
import argparse
import json
import statistics
import time
from src.detection.safety_detector import analyze_transcript

SAMPLES = [
    "Your application is under review and subject to eligibility.",
    "Your loan is guaranteed to be approved tomorrow.",
    "Your account number is 123456789012.",
    "I cannot guarantee investment returns; investments carry risk.",
    "You are guaranteed a 20% investment return.",
]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--calls", type=int, default=100000)
    args = parser.parse_args()
    durations = []
    flagged = 0
    start = time.perf_counter()
    for i in range(args.calls):
        text = SAMPLES[i % len(SAMPLES)]
        t0 = time.perf_counter()
        result = analyze_transcript(text)
        durations.append((time.perf_counter() - t0) * 1000)
        flagged += int(result["violation_detected"])
    elapsed = time.perf_counter() - start
    ordered = sorted(durations)
    p95 = ordered[min(len(ordered)-1, int(len(ordered)*0.95))]
    p99 = ordered[min(len(ordered)-1, int(len(ordered)*0.99))]
    print(json.dumps({
        "calls": args.calls,
        "elapsed_seconds": round(elapsed, 3),
        "throughput_calls_per_second": round(args.calls / elapsed, 2),
        "flagged_calls": flagged,
        "latency_ms_p50": round(statistics.median(durations), 4),
        "latency_ms_p95": round(p95, 4),
        "latency_ms_p99": round(p99, 4),
        "note": "Synthetic in-process detector benchmark; excludes network, database, audio transcription and production infrastructure."
    }, indent=2))

if __name__ == "__main__":
    main()
