
import json
import time
import tracemalloc

from src.policy_engine import audit_calls
from src.ingestion import validate_call

# Load existing sample calls
with open("src/sample_calls.json", "r", encoding="utf-8") as file:
    sample_calls = json.load(file)

# Generate synthetic calls using existing sample structures
def generate_calls(count):
    calls = []

    for i in range(count):
        call = json.loads(json.dumps(sample_calls[i % len(sample_calls)]))
        call["call_id"] = f"BENCH_{i + 1:06d}"
        call["customer_id"] = f"CUST_{i + 1:06d}"

        # Avoid artificial duplicate transaction IDs
        for action in call.get("actions", []):
            if action.get("transaction_id"):
                action["transaction_id"] = f"TXN_{i}_{action['transaction_id']}"

        calls.append(call)

    return calls


def run_benchmark(count):
    calls = generate_calls(count)

    tracemalloc.start()
    start = time.perf_counter()

    validation_errors = 0

    for call in calls:
        errors = validate_call(call)
        if errors:
            validation_errors += 1

    results = audit_calls(calls)

    elapsed = time.perf_counter() - start
    current_memory, peak_memory = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    print(f"\nBenchmark: {count:,} calls")
    print(f"Validation errors: {validation_errors}")
    print(f"Audited results: {len(results)}")
    print(f"Execution time: {elapsed:.4f} seconds")
    print(f"Calls per second: {count / elapsed:.2f}")
    print(f"Peak memory: {peak_memory / (1024 * 1024):.2f} MB")


if __name__ == "__main__":
    for size in [1000, 10000, 100000]:
        run_benchmark(size)
