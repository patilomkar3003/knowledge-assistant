from sentence_transformers import SentenceTransformer

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

def generate_embeddings(chunks):
    texts=[chunk    ["text"] for chunk in chunks]
    embeddings=model.encode(texts)
    return embeddings


def generate_query_embedding(query):
    query_embedding = model.encode(query)
    return query_embedding

