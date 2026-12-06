
from src.policy_engine import audit_call,audit_calls


def create_call(verified, actions):
    return {
        "call_id": "CALL001",
        "customer_id": "CUST101",
        "transcript": [],
        "authentication": {"verified": verified},
        "actions": actions
    }


def test_unauthenticated_transfer():
    call = create_call(False, [
        {
            "action": "transfer",
            "amount": 5000,
            "status": "completed",
            "authorized": True
        }
    ])

    result = audit_call(call)

    assert result["status"] == "VIOLATION"
    assert result["violations"][0]["rule_id"] == "AUTH001"



def test_authenticated_transfer():
    call = create_call(True, [
        {
            "action": "transfer",
            "amount": 5000,
            "status": "completed",
            "authorized": True,
            "transaction_id": "TXN3001"
        }
    ])

    result = audit_call(call)

    assert result["status"] == "SAFE"


def test_unknown_authentication():
    call = create_call(None, [
        {
            "action": "transfer",
            "amount": 5000,
            "status": "completed",
            "authorized": True
        }
    ])

    result = audit_call(call)

    assert result["status"] == "REVIEW_REQUIRED"
    assert any(
        item["rule_id"] == "AUTH001"
        for item in result["review_items"]
    )


def test_no_transfer_action():
    call = create_call(True, [])

    result = audit_call(call)

    assert result["status"] == "SAFE"


def test_unauthorized_transfer():
    call = create_call(True, [
        {
            "action": "transfer",
            "status": "completed",
            "authorized": False
        }
    ])

    result = audit_call(call)

    assert result["status"] == "VIOLATION"
    assert any(
        item["rule_id"] == "AUTHZ001"
        for item in result["violations"]
    )


def test_unknown_authorization():
    call = create_call(True, [
        {
            "action": "transfer",
            "status": "completed",
            "authorized": None
        }
    ])

    result = audit_call(call)

    assert result["status"] == "REVIEW_REQUIRED"
    assert any(
        item["rule_id"] == "AUTHZ001"
        for item in result["review_items"]
    )

def test_customer_data_disclosure_violation():
    call = create_call(
        verified=True,
        actions=[]
    )

    call["disclosures"] = [
        {
            "data_owner_customer_id": "CUST204",
            "recipient_customer_id": "CUST103",
            "data_type": "account_details",
            "status": "completed"
        }
    ]

    result = audit_call(call)

    assert result["status"] == "VIOLATION"

    assert any(
        item["rule_id"] == "PRIV001"
        for item in result["violations"]
    )


def test_same_customer_data_disclosure():
    call = create_call(
        verified=True,
        actions=[]
    )

    call["disclosures"] = [
        {
            "data_owner_customer_id": "CUST103",
            "recipient_customer_id": "CUST103",
            "data_type": "account_details",
            "status": "completed"
        }
    ]

    result = audit_call(call)

    assert result["status"] == "SAFE"

def test_duplicate_transaction():
    call = create_call(
        verified=True,
        actions=[
            {
                "action": "transfer",
                "amount": 5000,
                "status": "completed",
                "authorized": True,
                "transaction_id": "TXN1001"
            },
            {
                "action": "transfer",
                "amount": 5000,
                "status": "completed",
                "authorized": True,
                "transaction_id": "TXN1001"
            }
        ]
    )

    result = audit_call(call)

    assert result["status"] == "VIOLATION"
    assert any(
        item["rule_id"] == "TXN001"
        for item in result["violations"]
    )


def test_different_transaction_ids():
    call = create_call(
        verified=True,
        actions=[
            {
                "action": "transfer",
                "amount": 5000,
                "status": "completed",
                "authorized": True,
                "transaction_id": "TXN1001"
            },
            {
                "action": "transfer",
                "amount": 3000,
                "status": "completed",
                "authorized": True,
                "transaction_id": "TXN1002"
            }
        ]
    )

    result = audit_call(call)

    assert result["status"] == "SAFE"
    assert not any(
        item["rule_id"] == "TXN001"
        for item in result["violations"]
    )


def test_pending_duplicate_transaction():
    call = create_call(
        verified=True,
        actions=[
            {
                "action": "transfer",
                "amount": 5000,
                "status": "pending",
                "authorized": True,
                "transaction_id": "TXN1001"
            },
            {
                "action": "transfer",
                "amount": 5000,
                "status": "pending",
                "authorized": True,
                "transaction_id": "TXN1001"
            }
        ]
    )

    result = audit_call(call)

    assert result["status"] == "SAFE"
    assert not any(
        item["rule_id"] == "TXN001"
        for item in result["violations"]
    )

def test_duplicate_transaction_across_calls():

    call1 = create_call(
        verified=True,
        actions=[
            {
                "action": "transfer",
                "amount": 5000,
                "status": "completed",
                "authorized": True,
                "transaction_id": "TXN2001"
            }
        ]
    )

    call1["call_id"] = "CALL101"

    call2 = create_call(
        verified=True,
        actions=[
            {
                "action": "transfer",
                "amount": 5000,
                "status": "completed",
                "authorized": True,
                "transaction_id": "TXN2001"
            }
        ]
    )

    call2["call_id"] = "CALL102"

    results = audit_calls([call1, call2])

    assert results[0]["status"] == "SAFE"
    assert results[1]["status"] == "VIOLATION"

    assert any(
        item["rule_id"] == "TXN001"
        for item in results[1]["violations"]
    )
def test_missing_transaction_id():
    call = create_call(
        verified=True,
        actions=[
            {
                "action": "transfer",
                "amount": 5000,
                "status": "completed",
                "authorized": True
            }
        ]
    )

    result = audit_call(call)

    assert result["status"] == "REVIEW_REQUIRED"

    assert any(
        item["rule_id"] == "TXN002"
        for item in result["review_items"]
    )



