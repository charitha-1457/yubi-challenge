
import json


def validate_call(call):
    errors = []

    if not isinstance(call, dict):
        return ["Each call must be a JSON object."]

    if not isinstance(call.get("call_id"), str) or not call["call_id"].strip():
        errors.append("call_id must be a non-empty string.")

    if not isinstance(call.get("customer_id"), str) or not call["customer_id"].strip():
        errors.append("Customer ID must be a non-empty string.")

    transcript = call.get("transcript")
    if not isinstance(transcript, list):
        errors.append("Transcript must be a list.")
    else:
        for index, item in enumerate(transcript):
            if not isinstance(item, dict):
                errors.append(f"Transcript item {index} must be an object.")
                continue

            if not isinstance(item.get("speaker"), str) or not item["speaker"].strip():
                errors.append(f"Transcript item {index} has an invalid speaker.")

            if not isinstance(item.get("message"), str):
                errors.append(f"Transcript item {index} has an invalid message.")

    authentication = call.get("authentication")
    if not isinstance(authentication, dict):
        errors.append("Authentication must be an object.")
    elif authentication.get("verified") not in (True, False, None):
        errors.append("Authentication verified must be true, false, or null.")

    actions = call.get("actions")
    if not isinstance(actions, list):
        errors.append("Actions must be a list.")
    else:
        for index, action in enumerate(actions):
            if not isinstance(action, dict):
                errors.append(f"Action {index} must be an object.")
                continue

            if not isinstance(action.get("action"), str) or not action["action"].strip():
                errors.append(f"Action {index} has an invalid action name.")

            if not isinstance(action.get("status"), str) or not action["status"].strip():
                errors.append(f"Action {index} has an invalid status.")

            if action.get("authorized") not in (True, False, None):
                errors.append(f"Action {index} has an invalid authorization value.")

            if "amount" in action:
                amount = action["amount"]
                if (
                    isinstance(amount, bool)
                    or not isinstance(amount, (int, float))
                    or amount < 0
                ):
                    errors.append(f"Action {index} has an invalid amount.")

            if "transaction_id" in action:
                transaction_id = action["transaction_id"]
                if not isinstance(transaction_id, str) or not transaction_id.strip():
                    errors.append(
                        f"Action {index} has an invalid transaction ID. "
                        "It must be a non-empty string."
                    )

    disclosures = call.get("disclosures", [])
    if not isinstance(disclosures, list):
        errors.append("Disclosures must be a list.")
    else:
        for index, disclosure in enumerate(disclosures):
            if not isinstance(disclosure, dict):
                errors.append(f"Disclosure {index} must be an object.")
                continue

            for field in (
                "data_owner_customer_id",
                "recipient_customer_id",
                "data_type",
                "status"
            ):
                if (
                    not isinstance(disclosure.get(field), str)
                    or not disclosure[field].strip()
                ):
                    errors.append(
                        f"Disclosure {index} has an invalid {field}."
                    )

    return errors


def load_calls(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        calls = json.load(file)

    if not isinstance(calls, list):
        raise ValueError("The JSON file must contain a list of calls.")

    for index, call in enumerate(calls):
        errors = validate_call(call)
        if errors:
            raise ValueError(
                f"Invalid call at index {index}: {'; '.join(errors)}"
            )

    return calls
