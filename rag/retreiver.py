from sklearn.metrics.pairwise import cosine_similarity

def retrieve_relevant_policies(arch_vector, records, top_k):
    scored = []

    for record in records:
        score = cosine_similarity(
            [arch_vector],
            [record["vector"]]
        )[0][0]

        scored.append({
            "text": record["text"],
            "score": score,
            "metadata": record["metadata"]
        })

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_k]
