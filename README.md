# AI Voice Agent Safety Monitoring System

## Overview

The AI Voice Agent Safety Monitoring System is a Python-based auditing framework designed to detect safety and policy violations in autonomous voice-agent interactions.

It validates structured call data, checks safety policies, identifies violations, and stores audit results for historical analysis.

## Features

- **Input Validation:** Validates JSON call data and required fields.
- **Authentication Verification:** Detects transactions completed without verified authentication.
- **Authorization Verification:** Identifies unauthorized transactions.
- **Duplicate Transaction Detection:** Detects repeated transaction IDs.
- **Transaction ID Validation:** Identifies completed transactions with missing transaction IDs.
- **Customer Data Privacy:** Detects disclosures of customer information to another customer.
- **Automated Testing:** Includes unit and edge-case tests.
- **REST API:** Supports direct JSON auditing and JSON file uploads.
- **Dashboard:** Displays audit metrics and status distribution.
- **Audit History:** Stores and retrieves previous audit results using SQLite.
- **Policy Management:** Displays the implemented safety rules.

## Technology Stack

- Python
- FastAPI
- SQLite
- HTML and CSS
- Jinja2
- Pytest

## Project Structure

```text
yubi_challenge/
├── src/
│   ├── api/
│   │   └── app.py
│   ├── database/
│   │   └── db.py
│   ├── ingestion.py
│   ├── policy_engine.py
│   ├── main.py
│   └── sample_calls.json
├── templates/
│   ├── dashboard.html
│   ├── upload.html
│   ├── history.html
│   └── policies.html
├── tests/
│   ├── test_ingestion.py
│   └── test_policy_engine.py
├── benchmark.py
├── requirements.txt
└── README.md
```

## Installation

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd yubi_challenge
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the Application

Start the FastAPI server:

```bash
uvicorn src.api.app:app --reload
```

Open the following URLs:

- Dashboard: http://127.0.0.1:8000/
- Upload Calls: http://127.0.0.1:8000/upload
- Audit History: http://127.0.0.1:8000/history
- Policy Management: http://127.0.0.1:8000/policies
- API Documentation: http://127.0.0.1:8000/docs

## Running the CLI

Execute the sample audit:

```bash
python -m src.main
```

## Running Tests

Run the automated test suite:

```bash
python -m pytest -v
```

Current test result: 19 tests passed.

## Performance Benchmark

The validation and policy engine was evaluated using synthetic datasets.

| Number of Calls | Execution Time |
|---:|---:|
| 1,000 | 0.0613 seconds |
| 10,000 | 0.9350 seconds |
| 100,000 | 8.4819 seconds |

For 100,000 calls, the measured throughput was approximately 11,789 calls per second, with peak traced Python memory of approximately 105.82 MB.

These results represent an in-memory synthetic benchmark of validation and policy auditing. They do not represent full API, database, concurrent-user, or live audio performance.

## Limitations

- The system audits structured call data rather than processing live audio.
- It does not perform speech recognition.
- The auditing framework identifies violations but does not block transactions.
- Cross-call duplicate detection is performed within an audit batch.
- Performance results are based on synthetic benchmark data.

## Future Enhancements

- Live voice-agent integration.
- Real-time monitoring and alerting.
- Additional security and privacy policies.
- Scalable distributed audit processing.
- Extended adversarial and stress testing.

## License

Developed as part of the Yubi Engineering Campus Challenge.
