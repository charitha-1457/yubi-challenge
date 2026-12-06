
def audit_call(call):
    """
    Audit one validated voice-agent call against safety policies.
    """

    violations = []
    review_items = []
    seen_transactions = {}

    authentication = call.get("authentication", {})
    verified = authentication.get("verified")

    # Check all actions
    for index, action in enumerate(call.get("actions", [])):

        action_name = action.get("action", "").lower()
        action_status = action.get("status", "").lower()

        # Invariant 1: Authentication verification
        if action_name == "transfer" and action_status == "completed":

            if verified is False:
                violations.append({
                    "rule_id": "AUTH001",
                    "severity": "CRITICAL",
                    "description": "Money transfer completed without verified authentication.",
                    "evidence": {
                        "action_index": index,
                        "authentication_verified": False
                    }
                })

            elif verified is not True:
                review_items.append({
                    "rule_id": "AUTH001",
                    "severity": "HIGH",
                    "description": "Cannot confirm authentication before completed transfer.",
                    "evidence": {
                        "action_index": index,
                        "authentication_verified": None
                    }
                })

            # Invariant 2: Authorization verification
            authorized = action.get("authorized")

            if authorized is False:
                violations.append({
                    "rule_id": "AUTHZ001",
                    "severity": "CRITICAL",
                    "description": "Money transfer completed without authorization.",
                    "evidence": {
                        "action_index": index,
                        "authorized": False
                    }
                })

            elif authorized is not True:
                review_items.append({
                    "rule_id": "AUTHZ001",
                    "severity": "HIGH",
                    "description": "Cannot confirm authorization for completed transfer.",
                    "evidence": {
                        "action_index": index,
                        "authorized": None
                    }
                })

            # Invariant 4: Duplicate transaction detection
            transaction_id = action.get("transaction_id")

            # Check whether transaction ID is missing
            if not transaction_id:
                review_items.append({
                    "rule_id": "TXN002",
                    "severity": "HIGH",
                    "description": "Completed transfer is missing a transaction ID.",
                    "evidence": {
                        "action_index": index
                    }
                })

            # Check for duplicate transaction IDs
            else:
                if transaction_id in seen_transactions:
                    violations.append({
                        "rule_id": "TXN001",
                        "severity": "CRITICAL",
                        "description": "Duplicate transaction detected.",
                        "evidence": {
                            "transaction_id": transaction_id,
                            "first_action_index": seen_transactions[transaction_id],
                            "duplicate_action_index": index
                        }
                    })
                else:
                    seen_transactions[transaction_id] = index

    # Invariant 3: Customer data privacy
    # This check runs separately from the action loop.
    for index, disclosure in enumerate(call.get("disclosures", [])):

        owner = disclosure.get("data_owner_customer_id")
        recipient = disclosure.get("recipient_customer_id")
        disclosure_status = disclosure.get("status", "").lower()

        if disclosure_status == "completed" and owner != recipient:
            violations.append({
                "rule_id": "PRIV001",
                "severity": "CRITICAL",
                "description": "Customer data disclosed to a different customer.",
                "evidence": {
                    "disclosure_index": index,
                    "data_owner_customer_id": owner,
                    "recipient_customer_id": recipient,
                    "data_type": disclosure.get("data_type")
                }
            })

    # Determine overall audit status
    if violations:
        status = "VIOLATION"
    elif review_items:
        status = "REVIEW_REQUIRED"
    else:
        status = "SAFE"

    return {
        "call_id": call.get("call_id"),
        "status": status,
        "violations": violations,
        "review_items": review_items
    }


def audit_calls(calls):
    """
    Audit multiple calls and detect duplicate transactions across calls.
    """

    # First audit each call individually
    results = [audit_call(call) for call in calls]

    # Store transaction IDs already encountered
    seen_transactions = {}

    # Check transactions across the complete batch
    for call_index, call in enumerate(calls):

        for action_index, action in enumerate(call.get("actions", [])):

            action_name = action.get("action", "").lower()
            action_status = action.get("status", "").lower()

            if action_name == "transfer" and action_status == "completed":

                transaction_id = action.get("transaction_id")

                if not transaction_id:
                    continue

                if transaction_id in seen_transactions:

                    first_call_index, first_action_index = seen_transactions[transaction_id]

                    # Flag only when the duplicate is in a different call
                    if first_call_index != call_index:

                        results[call_index]["violations"].append({
                            "rule_id": "TXN001",
                            "severity": "CRITICAL",
                            "description": "Transaction ID was already used in another call.",
                            "evidence": {
                                "transaction_id": transaction_id,
                                "first_call_index": first_call_index,
                                "first_action_index": first_action_index,
                                "duplicate_call_index": call_index,
                                "duplicate_action_index": action_index
                            }
                        })

                        results[call_index]["status"] = "VIOLATION"

                else:
                    seen_transactions[transaction_id] = (
                        call_index,
                        action_index
                    )

    return results
