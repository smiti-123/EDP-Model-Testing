def derive_status(policy_text, llm_output):
    text = llm_output.lower()

    if "contradiction" in text:
        return "Contradiction", False

    if "not evidenced" in text or "no evidence" in text:
        return "Not Evidenced", False

    if "partially compliant" in text:
        return "Partially Compliant", True

    if "compliant" in text:
        return "Compliant", True

    return "Not Evidenced", False
