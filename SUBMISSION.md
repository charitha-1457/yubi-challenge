# Problem 4: AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Kommavarapu Charithasri  
**Institution & Roll Identifier:** VIT-AP University,23BCE9876
**GitHub Repository Link:** (https://github.com/charitha-1457/yubi-challenge)
**Target Commit Hash:** 0f8987672757beebd214c85721400c12563ec796

## 1. Problem Definition

Autonomous voice agents may execute sensitive transactions and process confidential customer information. Without proper validation, they may perform transactions without authentication or authorization, duplicate transactions, or disclose one customer's information to another.

The objective is to build a structured auditing framework that validates voice-agent call records and detects violations of defined safety invariants.

## 2. Solution Approach with Use Case

The system follows this user workflow:

1. The user uploads a JSON file containing call records or submits records through the REST API.
2. The ingestion module validates the structure and required fields.
3. The policy engine evaluates each call against configured safety rules.
4. Calls are classified as SAFE, VIOLATION, or REVIEW_REQUIRED.
5. Detailed results and violation evidence are stored in SQLite.
6. Users view audit metrics, detailed reports, and historical records through the dashboard.

**Decision trade-offs:** Python and FastAPI were selected for rapid development and modular implementation. SQLite was selected for lightweight persistent storage without requiring a separate database server. Unknown authentication and authorization states are conservatively flagged for review.

## 3. User Interface Design

The web interface provides:

- Dashboard with total calls, safe calls, violations, review-required calls, and status distribution.
- JSON upload interface with audit results.
- Detailed audit reports with rule IDs, severity, and evidence.
- Audit history with search and status/severity filters.
- Policy Management page displaying implemented safety rules.

## 4. System Architecture & Technical Approach

The architecture consists of ingestion, validation, policy evaluation, persistence, API, and presentation layers.

The policy engine evaluates domain invariants using deterministic conditional rules.

Implemented policies:

- AUTH001: Authentication verification.
- AUTHZ001: Transaction authorization.
- TXN001: Duplicate transaction detection.
- TXN002: Missing transaction ID detection.
- PRIV001: Cross-customer data disclosure detection.

Python dictionaries and lists represent call records, actions, violations, and review items. Sets are used for tracking transaction IDs during batch duplicate detection. SQLite stores audit records, with JSON serialization for detailed results.

The implementation uses deterministic rule-based evaluation rather than machine learning because the required checks are explicit and auditable.

## 5. Invariants, Concurrency & Edge Conditions

The system enforces the following audit invariants:

- Completed transfers without verified authentication are flagged.
- Completed transfers without authorization are flagged.
- Duplicate completed transaction IDs within a batch are detected.
- Completed transfers missing transaction IDs require review.
- Cross-customer disclosures are flagged.
- Unknown authentication or authorization states require review.

Testing covers malformed inputs, missing fields, authentication and authorization failures, privacy violations, missing transaction IDs, and duplicate transaction IDs.

The current implementation does not establish concurrent-processing guarantees, transaction blocking, or cross-batch duplicate detection.

## 6. Empirical Benchmarks & Performance Metrics



The system was benchmarked using synthetic datasets generated from repeated sample call structures with modified call, customer, and transaction identifiers.

**Benchmark Results**

| Calls | Execution Time | Throughput | Peak Memory |
|---|---:|---:|---:|
| 1,000 | 0.1310 s | 7,631.76 calls/s | 1.05 MB |
| 10,000 | 0.9007 s | 11,101.88 calls/s | 10.59 MB |
| 100,000 | 8.7197 s | 11,468.31 calls/s | 105.82 MB |

All three benchmark runs completed with zero validation errors, and the expected number of calls was audited successfully.

**Benchmark Environment**
- Processor: Intel Core i5-6300U @ 2.40 GHz
- RAM: 7.84 GB
- Operating System: Windows 10 Pro (Build 19045)
- Python: 3.12.0

**Assumptions and Scope:** The benchmark measures in-memory input validation and policy-engine execution using synthetic data. It excludes FastAPI request handling, SQLite operations, network overhead, and concurrent workloads. Results represent measurements from the stated local environment.
## 7. Trade-Off Analysis & Scalability Limits

The implementation prioritizes simplicity, deterministic decisions, and explainable audit evidence.

The current batch implementation materializes call records and audit results in memory. At 10× the tested volume (1 million calls), memory consumption and batch processing time are expected to increase. This is an extrapolated risk, not a measured result.

SQLite may also become a write bottleneck under concurrent workloads. Proposed improvements include streaming ingestion, chunk-based auditing, asynchronous processing, a production database with appropriate indexing, and distributed workers.

The current benchmark does not establish production capacity or concurrent throughput.

## 8. AI Assistance Audit Log (Mandatory)

**AI tool utilized:** OpenAI ChatGPT (GPT-6).

AI assistance was used for implementation guidance, debugging, test development, and documentation.

**Flawed suggestion and technical correction:** An initial dashboard implementation used inline Jinja arithmetic for chart widths. This caused an error in the dashboard template. The calculation was moved into JavaScript, using values rendered by Jinja. The dashboard then displayed the chart correctly.

AI-generated suggestions were checked by running the application and automated tests. Final performance figures are based on locally executed benchmark results.