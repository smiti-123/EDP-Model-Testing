def build_prompt(architecture_text, retrieved_policies):
    policies_json = []

    for item in retrieved_policies:
        policies_json.append({
            "policy_document": item["metadata"]["policy_document"],
            "policy_clause": item["text"]
        })

    return f"""
You are an Enterprise Architecture and Compliance Review Assistant.

STRICT RULES (NO EXCEPTIONS):
- Base conclusions strictly on provided documents
- Never assume compliance
- Missing evidence → Not Evidenced
- If architecture contradicts policy → Contradiction
- Be conservative
- Cite evidence explicitly

Architecture Document:
{architecture_text}

Policy Clauses (JSON):
{policies_json}

TASK:
For EACH policy clause, return a JSON ARRAY.
Each array element MUST have EXACTLY these fields:

- policy_document (string)
- policy_clause (string)
- compliance_status (Compliant | Partially Compliant | Not Evidenced | Contradiction)
- evidence_from_architecture (string or "None")
- evidence_from_policy (string)
- recommendation (string)

OUTPUT FORMAT:
Return ONLY valid JSON.
Do NOT add explanations.
Do NOT add markdown.
Do NOT add extra text.

Example output:
[
  {{
    "policy_document": "security_policy.pdf",
    "policy_clause": "...",
    "compliance_status": "Not Evidenced",
    "evidence_from_architecture": "None",
    "evidence_from_policy": "Policy requires encryption at rest",
    "recommendation": "Enable encryption at rest using CMEK"
  }}
]
"""
