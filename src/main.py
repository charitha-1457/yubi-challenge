
from pathlib import Path

from src.ingestion import load_calls
from src.policy_engine import audit_calls


def main():
    # Locate the sample JSON file
    data_file = Path(__file__).with_name("sample_calls.json")

    # Step 1: Load and validate calls
    calls = load_calls(data_file)

    print("\nAI VOICE AGENT SAFETY MONITORING SYSTEM")
    print("=" * 45)

    # Step 2: Audit all calls together
    results = audit_calls(calls)

    # Step 3: Display audit results
    for result in results:

        print(f"\nCall ID: {result['call_id']}")
        print(f"Audit Status: {result['status']}\n")

        # Display detected violations
        for violation in result["violations"]:
            print(f"Rule: {violation['rule_id']}")
            print(f"Severity: {violation['severity']}")
            print(f"Details: {violation['description']}")

        # Display calls requiring manual review
        for item in result["review_items"]:
            print(f"Review Required: {item['description']}")

    print("\n" + "=" * 45)
    print("AUDIT COMPLETED")


if __name__ == "__main__":
    main()
