from qdrant_client import QdrantClient, models
import uuid
from qdrant_client.models import Filter, FieldCondition, MatchValue
from qdrant_client.http.exceptions import UnexpectedResponse
from qdrant_client.models import Filter, FieldCondition, MatchValue



import os

client = QdrantClient(
    url=os.getenv("QDRANT_URL", "http://localhost:6333")
)

def create_collection():
    if not client.collection_exists("document_chunks"):
        client.create_collection(
            collection_name="document_chunks",
            vectors_config=models.VectorParams(
                size=384,
                distance=models.Distance.COSINE
            )
        )
        print("Collection created successfully!")
    else:
        print("Collection already exists!")


def store_chunks(chunk_data, embeddings):
    points = []

    for chunk, embedding in zip(chunk_data, embeddings):
        point = models.PointStruct(
            id=str(uuid.uuid4()),
            vector=embedding.tolist(),
            payload=chunk
        )

        points.append(point)

    client.upsert(
        collection_name="document_chunks",
        points=points
    )

    print(f"Successfully stored {len(points)} chunks!")


def search_similar_chunks(query_embedding, top_k=3, document_id=None):
    query_filter = None

    if document_id is not None:
        query_filter = Filter(
            must=[
                FieldCondition(
                    key="document_id",
                    match=MatchValue(value=document_id)
                )
            ]
        )

    results = client.query_points(
        collection_name="document_chunks",
        query=query_embedding.tolist(),
        query_filter=query_filter,
        limit=top_k,
        with_payload=True
    )

    filtered_results = [
    result for result in results.points
    if result.score >= 0.13
]
    return filtered_results



def delete_document_chunks(document_id):
    # Delete all Qdrant points belonging to this document

    query_filter = Filter(
        must=[
            FieldCondition(
                key="document_id",
                match=MatchValue(value=document_id)
                )
            ]
)
    client.delete(
    collection_name="document_chunks",
    points_selector=models.FilterSelector(
        filter=query_filter
    )
)
    print("deleted")
    return f"Deleted chunks for document ID {document_id}"


def get_all_document_chunks():
    all_records = []
    offset = None

    while True:
        records, next_page = client.scroll(
            collection_name="document_chunks",
            limit=100,
            offset=offset,
            with_payload=True,
            with_vectors=False
        )

        all_records.extend(records)

        if next_page is None:
            break

        offset = next_page

    return all_records


