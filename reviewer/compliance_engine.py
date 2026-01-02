import vertexai
from vertexai.generative_models import GenerativeModel
from config.settings import PROJECT_ID, REGION, LLM_MODEL

vertexai.init(project=PROJECT_ID, location=REGION)

model = GenerativeModel(LLM_MODEL)

def run_compliance_review(prompt):
    response = model.generate_content(prompt)
    return response.text
