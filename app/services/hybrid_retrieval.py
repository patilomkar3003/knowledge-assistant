from app.services.vector_db_service import search_similar_chunks
from app.services.embedding_service import generate_query_embedding
from app.services.sparse_retrieval import search_sparse


def hybrid_search(query, candidate_k=10, document_id=None):
    query_embedding = generate_query_embedding(query)

    dense_results = search_similar_chunks(
        query_embedding,
        top_k=candidate_k,
        document_id=document_id
    )

    sparse_results = search_sparse(
        query,
        top_k=candidate_k,
        document_id=document_id
    )
    chunk_data = {}

    rrf_scores = {}
    for rank, result in enumerate(dense_results, start=1):
        document_id = result.payload["document_id"]
        chunk_number = result.payload["chunk_number"]

        chunk_id = (document_id, chunk_number)
        chunk_data[chunk_id] = {
            "text": result.payload["text"],
            "metadata": {
                "document_id": document_id,
                "filename": result.payload["filename"],
                "chunk_number": chunk_number
            }
}
        
        score = 1 / (60 + rank)

        rrf_scores[chunk_id] = score

    for rank, result in enumerate(sparse_results, start=1):
        document_id = result["metadata"]["document_id"]
        chunk_number = result["metadata"]["chunk_number"]

        chunk_id = (document_id, chunk_number)
        chunk_data[chunk_id] = {
            "text": result["text"],
            "metadata": result["metadata"]
}
        

        score = 1 / (60 + rank)

        rrf_scores[chunk_id] = rrf_scores.get(chunk_id, 0) + score

    sorted_chunks = sorted(
        rrf_scores.items(),
        key=lambda item: item[1],
        reverse=True
    )

    final_results = []
    for chunk_id, score in sorted_chunks[:candidate_k]:
        result = {
            "text": chunk_data[chunk_id]["text"],
            "metadata": chunk_data[chunk_id]["metadata"],
            "rrf_score": score
        }

        final_results.append(result)

    return final_results


