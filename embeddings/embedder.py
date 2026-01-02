import vertexai
from vertexai.preview.language_models import TextEmbeddingModel
from config.settings import PROJECT_ID, REGION

vertexai.init(project=PROJECT_ID, location=REGION)

model = TextEmbeddingModel.from_pretrained("text-embedding-004")

def embed_texts(texts):
    embeddings = []
    for text in texts:
        vector = model.get_embeddings([text])[0].values
        embeddings.append(vector)
    return embeddings
