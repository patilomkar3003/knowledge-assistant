from rank_bm25 import BM25Okapi
from app.services.vector_db_service import get_all_document_chunks
from app.services.vector_db_service import search_similar_chunks
from app.services.embedding_service import generate_query_embedding
from app.services.sparse_retrieval import search_sparse

from app.services.hybrid_retrieval import hybrid_search



test_queries = [
    "confidential company information",
    "employee leave policy",
    "data security and protection",
    "company working hours",
    "employee responsibilities"
]


for query in test_queries:
    print("\nQUERY:", query)

    dense_results = search_similar_chunks(
        generate_query_embedding(query)
    )

    sparse_results = search_sparse(query)

    hybrid_results = hybrid_search(query)

    print("Dense:", dense_results)
    print("---------------------------------------------------")
    print("Sparse:", sparse_results)

