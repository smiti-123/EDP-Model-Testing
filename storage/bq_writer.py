from google.cloud import bigquery
from datetime import datetime
import uuid

PROJECT = "tonal-baton-481711-d5"
DATASET = "compliance_results"
LOCATION = "US"   # ← THIS IS THE KEY FIX

client = bigquery.Client(project=PROJECT, location=LOCATION)


def insert_architecture_run(architecture_name, compliant, violated):
    run_id = str(uuid.uuid4())
    

    row = {
        "run_id": run_id,
        "architecture_name": architecture_name,
        "run_timestamp": datetime.utcnow().isoformat(),
        "overall_compliant_count": int(compliant),
        "overall_violation_count": int(violated)
    }

    table = client.get_table(f"{PROJECT}.{DATASET}.architecture_runs_v1")
    print("TABLE SCHEMA SEEN BY API:")
    for field in table.schema:
        print(field.name)


    errors = client.insert_rows_json(
        f"{PROJECT}.{DATASET}.architecture_runs_v1",
        [row]
    )


    if errors:
        raise RuntimeError(f"BigQuery insert failed: {errors}")


    return run_id


def insert_policy_result(
    run_id,
    architecture_name,
    policy_document,
    policy_text,
    status,
    evidence_found,
    recommendation,
    full_report
):
    row = {
        "run_id": run_id,
        "architecture_name": architecture_name,
        "policy_document": policy_document,
        "policy_text": policy_text,
        "compliance_status": status,
        "evidence_found": evidence_found,
        "recommendation": recommendation,
        "full_report": full_report,
        "created_at": datetime.utcnow().isoformat()

    }

    client.insert_rows_json(
        f"{PROJECT}.{DATASET}.policy_results",
        [row]
    )
