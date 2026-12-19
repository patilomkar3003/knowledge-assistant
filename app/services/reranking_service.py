from sentence_transformers import CrossEncoder

# Load model once when the service is imported
reranker = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)


def rerank_results(query, results, top_k=3):

    if not results:
        return []

    # Create query-document pairs
    pairs = [
        [query, result["text"]]
        for result in results
    ]

    # Generate relevance scores
    scores = reranker.predict(pairs)

    # Attach scores to results
    for result, score in zip(results, scores):
        result["rerank_score"] = float(score)

    # Sort by reranking score
    reranked_results = sorted(
        results,
        key=lambda result: result["rerank_score"],
        reverse=True
    )

    # Return top results
    return reranked_results[:top_k]