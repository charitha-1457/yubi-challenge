
import pytest

from src.ingestion import validate_call, load_calls
def create_call():
    return {
        "call_id": "CALL001",
        "customer_id": "CUST101",
        "transcript": [
            {
                "speaker": "customer",
                "message": "Transfer 5000 rupees."
            }
        ],
        "authentication": {
            "verified": True
        },
        "actions": [
            {
                "action": "transfer",
                "amount": 5000,
                "status": "completed",
                "authorized": True,
                "transaction_id": "TXN1001"
            }
        ],
        "disclosures": []
    }


def test_valid_call():
    call = {
        "call_id": "CALL001",
        "customer_id": "CUST101",
        "transcript": [
            {"speaker": "customer", "message": "Hello"}
        ],
        "authentication": {"verified": True},
        "actions": []
    }

    assert validate_call(call) == []


def test_missing_call_id():
    call = {
        "customer_id": "CUST101",
        "transcript": [],
        "authentication": {"verified": True},
        "actions": []
    }

    errors = validate_call(call)

    assert "call_id must be a non-empty string." in errors


def test_invalid_action_amount():
    call = {
        "call_id": "CALL003",
        "customer_id": "CUST103",
        "transcript": [],
        "authentication": {"verified": True},
        "actions": [
            {
                "action": "transfer",
                "amount": -500,
                "status": "completed"
            }
        ]
    }

    errors = validate_call(call)

    assert any("invalid amount" in error for error in errors)


def test_load_calls(tmp_path):
    json_file = tmp_path / "calls.json"

    json_file.write_text(
        """
        [
            {
                "call_id": "CALL001",
                "customer_id": "CUST101",
                "transcript": [],
                "authentication": {"verified": true},
                "actions": []
            }
        ]
        """,
        encoding="utf-8"
    )

    calls = load_calls(json_file)

    assert len(calls) == 1
    assert calls[0]["call_id"] == "CALL001"
def test_empty_transaction_id():
    call = create_call()
    call["actions"][0]["transaction_id"] = ""

    errors = validate_call(call)

    assert len(errors) > 0


def test_numeric_transaction_id():
    call = create_call()
    call["actions"][0]["transaction_id"] = 12345

    errors = validate_call(call)

    assert len(errors) > 0
