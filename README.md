## Performance Benchmark

### Benchmark Configuration

- Benchmark type: Synthetic in-process
- Execution environment: Python virtual environment
- Total benchmark calls: 100,000

### Results

| Metric | Result |
|---|---:|
| Total calls | 100,000 |
| Execution time | 1.728 seconds |
| Throughput | 57,886.84 calls/second |
| Flagged calls | 40,000 |
| P50 latency | 0.0167 ms |
| P95 latency | 0.0228 ms |
| P99 latency | 0.0343 ms |

### Limitations

These measurements represent synthetic in-process detector performance only. They exclude network communication, database operations, audio transcription and production infrastructure overhead.

The benchmark demonstrates the performance of the rule-based detection engine and should not be interpreted as end-to-end production capacity.

Detailed results are available in `benchmark_results.json`.