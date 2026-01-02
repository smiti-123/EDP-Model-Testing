class VectorStore():
    def __init__(self):
        self.records = []

    def add(self, text, vector, metadata):
        self.records.append({
            "text": text,
            "vector": vector,
            "metadata": metadata
        })

    def get_all(self):
        return self.records