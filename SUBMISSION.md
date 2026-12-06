# Problem 4 – AI Voice Agent Safety & Invariant Verification
**Candidate Name:** [Your full name]  
**Institution & Roll Identifier:** [College name | Roll number]  
**GitHub Repository Link:** [Paste repository URL]  
**Target Commit Hash:** [Paste exact commit SHA before submission]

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
Run `python -m scripts.benchmark --calls 100000` and paste the actual measured throughput, p50/p95/p99 detector latency, elapsed time, machine CPU/RAM, OS and Python version here. The script measures synthetic in-process rule evaluation only; it excludes network, database, audio transcription and production infrastructure. No unmeasured performance claim is made.

## 7. Trade-Offs and Scalability Limits
Regex rules are fast, deterministic and explainable but cannot reliably understand all context, paraphrases, sarcasm or multi-turn meaning. SQLite simplifies local execution but limits write concurrency. At 10x scale, introduce a durable message queue, horizontally scaled stateless workers, PostgreSQL partitioning, bounded batch sizes, backpressure, centralized metrics and a validated semantic classifier with human review. End-to-end capacity must be load-tested.

## 8. AI Assistance Audit Log
ChatGPT was used to assist with architecture, code drafting, test design and documentation; VS Code was used for implementation and execution. An initial phrase-matching idea could incorrectly flag a disclaimer such as “I cannot guarantee approval” because it contains the word “guarantee.” The implementation was revised to add an explicit disclaimer-context exclusion and a regression test. All generated code and benchmark outputs must be reviewed and verified by the candidate before submission.
