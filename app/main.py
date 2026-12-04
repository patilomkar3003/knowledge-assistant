from fastapi import FastAPI
from app.routes import document_routes

app = FastAPI()

app.include_router(document_routes.router)

@app.get("/")
def home():
    return {"message": "Enterprise Knowledge Assistant API"}

