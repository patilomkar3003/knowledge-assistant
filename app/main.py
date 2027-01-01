from fastapi import FastAPI
from app.routes import document_routes
from app.services.vector_db_service import create_collection
from app.services.sparse_retrieval import load_sparse_data

app = FastAPI()


@app.on_event("startup")
def startup_event():
    create_collection()
    load_sparse_data()


app.include_router(document_routes.router)


@app.get("/")
def home():
    return {"message": "Enterprise Knowledge Assistant API"}