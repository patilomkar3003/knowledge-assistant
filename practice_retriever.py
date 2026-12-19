from langchain_core.documents import Document

from qdrant_client import QdrantClient
from langchain_qdrant import QdrantVectorStore
from langchain_huggingface import HuggingFaceEmbeddings


embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

client = QdrantClient(
    url="http://localhost:6333"
)

vector_store = QdrantVectorStore(
    client=client,
    collection_name="document_chunks",
    embedding=embeddings,
    content_payload_key="text",
    metadata_payload_key=None
)
retriever = vector_store.as_retriever(
    search_kwargs={"k": 3}
)
query = "What is this document is about?"
documents = retriever.invoke(query)

for doc in documents:
    print("Content:", doc.page_content)
    print("Metadata:", doc.metadata)

