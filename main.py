import os
from config.settings import BUCKET_NAME, TOP_K_POLICIES
# from storage import gcs_client
import storage
from ingestion import pdf_parser, chunker
from embeddings import embedder
from vector_db import vector_store
from rag import retreiver, prompt_builder
from reviewer import compliance_engine


from storage import bq_writer
from reviewer import result_parser 

ARCH_PATH = r"C:\Users\smiti\OneDrive\Desktop\architecture\HELLON4.pdf"
POLICY_DIR = r"C:\Users\smiti\OneDrive\Desktop\policies"
print("I am Ayush")
store = vector_store.VectorStore()


from google import cloud

def upload_file(local_path, bucket_name, dest_path):
    client = cloud.storage.Client()
    bucket = client.bucket(bucket_name)
    blob = bucket.blob(dest_path)
    blob.upload_from_filename(local_path)
    return f"gs://{bucket_name}/{dest_path}"



# Load policy documents
for policy_file in os.listdir(POLICY_DIR):
    path = os.path.join(POLICY_DIR, policy_file)

    upload_file(path, BUCKET_NAME, f"policies/{policy_file}")

    text = pdf_parser.extract_text(path)
    chunks = chunker.chunk_text(text)
    vectors = embedder.embed_texts(chunks)

    for chunk, vector in zip(chunks, vectors):
        store.add(
            chunk,
            vector,
            {"policy_document": policy_file}
        )
print("Hello, Noni")
# Process architecture
upload_file(ARCH_PATH, BUCKET_NAME, "architectures/architecture.pdf")

arch_text = pdf_parser.extract_text(ARCH_PATH)
arch_vector = embedder.embed_texts([arch_text])[0]
print("Noni part 2")
# RAG retrieval
records = store.get_all()
relevant = retreiver.retrieve_relevant_policies(
    arch_vector,
    records,
    TOP_K_POLICIES
)

# Compliance review
prompt = prompt_builder.build_prompt(arch_text, relevant)
output = compliance_engine.run_compliance_review(prompt)

print("\n=== COMPLIANCE REVIEW REPORT ===\n")
print(output)

import json
import re

def extract_json_from_llm(output: str):
    """
    Extract and sanitize JSON array from LLM output
    """
    match = re.search(r'\[\s*{.*}\s*\]', output, re.DOTALL)
    if not match:
        raise ValueError("No JSON found in LLM output")

    raw_json = match.group()

    # 🔥 REMOVE INVALID ESCAPE SEQUENCES (like \x7f)
    sanitized = re.sub(r'\\x[0-9A-Fa-f]{2}', '', raw_json)

    return json.loads(sanitized)


results = extract_json_from_llm(output)

# Initialize counters
compliant_count = 0
violation_count = 0

# Store policy-wise results
for result in results:
    status, evidence_found = result_parser.derive_status(
        result["policy_clause"],
        result["compliance_status"]
    )

    #if status == "true":
    if evidence_found:
        compliant_count += 1
    else:
        violation_count += 1

#  NOW counts are ready → insert architecture run
run_id = bq_writer.insert_architecture_run(
    architecture_name="HELLON4.pdf",
    compliant=compliant_count,
    violated=violation_count
)

# Insert policy-level rows
for result in results:
    status, evidence_found = result_parser.derive_status(
        result["policy_clause"],
        result["compliance_status"]
    )

    bq_writer.insert_policy_result(
        run_id=run_id,
        architecture_name="HELLON4.pdf",
        policy_document=result["policy_document"],
        policy_text=result["policy_clause"],
        status=status,
        evidence_found=evidence_found,
        recommendation=result["recommendation"],
        full_report=json.dumps(result)
    )

print("Compliance results successfully stored in BigQuery")