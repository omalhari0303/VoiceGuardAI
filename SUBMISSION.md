# Problem 4 – AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Omal Hari

**Institution:** Vellore Institute of Technology

**Roll Number:** 23BHI10145

**GitHub Repository:** https://github.com/omalhari0303/VoiceGuardAI

**Target Commit Hash:** 2e875cb3b6bcc289d93353f296e2dd102364642a

---

## 1. Problem Definition
## 1. Problem Definition
Autonomous voice agents can make unauthorized promises, disclose sensitive information or produce other policy-inconsistent responses. The system audits transcripts, identifies configured risks, assigns severity and preserves an auditable record. The challenge statement specifies a target scale of 100,000 daily calls.

## 2. Solution Approach and Use Case
A transcript is submitted through the API. The detection layer checks transparent policy patterns, produces findings with matched evidence, assigns a risk score and level, and optionally stores the audit record. Operators inspect aggregate metrics and recent calls in a Streamlit dashboard. The deterministic baseline was selected for explainability, low latency and repeatable tests; its known semantic limitations are documented.

## 3. User Interface
The Streamlit dashboard displays audited, flagged and clean call counts, flag rate, risk breakdown, recent calls and a transcript analysis form.

## 4. System Architecture and Technical Approach
FastAPI exposes health, single-analysis, single-ingestion, batch-ingestion and metrics endpoints. A Python rule engine applies compiled regular-expression patterns for unauthorized financial promises, misleading return claims, likely PII exposure, credential disclosure and abusive language. SQLite stores call metadata, transcript, findings and risk. Streamlit consumes the API. The detector is stateless and can be replicated behind a load balancer; production scaling would use a queue, worker pool and PostgreSQL.

## 5. Invariants, Concurrency and Edge Conditions
Automated tests verify that an explicit loan-approval promise is flagged HIGH, a basic disclaimer is not flagged as that promise, likely account-number exposure is CRITICAL, a qualified safe example has no configured match, multiple findings are retained, and invalid API limits are rejected. Each API operation opens its own SQLite connection. SQLite is suitable for this single-node demonstration, not the final high-concurrency production store.
## 6. Empirical Benchmarks and Performance

The detector was evaluated using a synthetic in-process benchmark with 100,000 transcript-analysis calls.

### Benchmark Environment

- Processor: 12th Gen Intel Core i7-12700H
- RAM: 15.64 GB (approximately 16 GB)
- Operating System: Windows
- Python Version: 3.10.10
- Execution Environment: Python virtual environment

### Benchmark Results

| Metric | Measured Result |
|---|---:|
| Total calls | 100,000 |
| Execution time | 1.728 seconds |
| Throughput | 57,886.84 calls/second |
| Flagged calls | 40,000 |
| P50 latency | 0.0167 ms |
| P95 latency | 0.0228 ms |
| P99 latency | 0.0343 ms |

The benchmark demonstrates the performance of the deterministic rule-based detection engine under synthetic in-process execution.

**Limitations:** These measurements exclude network communication, database operations, audio transcription, concurrent API requests and production infrastructure overhead. Therefore, the measured throughput should not be interpreted as end-to-end production capacity. Further load testing is required to validate deployment scalability.

## 7. Trade-Offs and Scalability Limits
Regex rules are fast, deterministic and explainable but cannot reliably understand all context, paraphrases, sarcasm or multi-turn meaning. SQLite simplifies local execution but limits write concurrency. At 10x scale, introduce a durable message queue, horizontally scaled stateless workers, PostgreSQL partitioning, bounded batch sizes, backpressure, centralized metrics and a validated semantic classifier with human review. End-to-end capacity must be load-tested.

## 8. AI Assistance Audit Log
ChatGPT was used to assist with architecture, code drafting, test design and documentation; VS Code was used for implementation and execution. An initial phrase-matching idea could incorrectly flag a disclaimer such as “I cannot guarantee approval” because it contains the word “guarantee.” The implementation was revised to add an explicit disclaimer-context exclusion and a regression test. All generated code and benchmark outputs must be reviewed and verified by the candidate before submission.
