
from rank_bm25 import BM25Okapi
from app.services.vector_db_service import get_all_document_chunks

chunks = []
metadata = []
bm25 = None


def load_sparse_data():

    global chunks, metadata, bm25

    records = get_all_document_chunks()

    chunks = []
    metadata = []

    for record in records:

        chunks.append(record.payload["text"])

        metadata.append({
            "document_id": record.payload["document_id"],
            "filename": record.payload["filename"],
            "chunk_number": record.payload["chunk_number"]
        })

    if chunks:
        tokenized_chunks = [
            chunk.lower().split()
            for chunk in chunks
        ]

        bm25 = BM25Okapi(tokenized_chunks)
    else:
        bm25 = None

    print("Total chunks:", len(chunks))


def search_sparse(query, top_k=3, document_id=None):

    if not chunks:
        return []

    tokenized_query = query.lower().split()

    if document_id is None:
        current_bm25 = bm25
        current_chunks = chunks
        current_metadata = metadata

    else:
        filtered_chunks = []
        filtered_metadata = []

        for chunk, meta in zip(chunks, metadata):
            if meta["document_id"] == document_id:
                filtered_chunks.append(chunk)
                filtered_metadata.append(meta)

        if not filtered_chunks:
            return []

        tokenized_chunks = [
            chunk.lower().split()
            for chunk in filtered_chunks
        ]

        current_bm25 = BM25Okapi(tokenized_chunks)
        current_chunks = filtered_chunks
        current_metadata = filtered_metadata

    scores = current_bm25.get_scores(tokenized_query)

    top_indices = scores.argsort()[::-1][:top_k]

    results = []

    for index in top_indices:
        results.append({
            "text": current_chunks[index],
            "score": float(scores[index]),
            "metadata": current_metadata[index]
        })

    return results
