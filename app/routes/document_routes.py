from fastapi import APIRouter,HTTPException
from app.schemas.document_schema import DocumentCreate
from app.services.document_service import create_document
from app.services.document_service import get_all_documents
from app.services.document_service import get_document
from app.services.document_service import delete_document

router = APIRouter()
@router.get("/documents")
def get_documents():
    result= get_all_documents()
    return {"message": "Document route is working",
            "documents": result}

@router.post("/documents")
def create_document_route(document: DocumentCreate):
    result = create_document(document.model_dump())
    return {
        "message": "Document created successfully",
        "document": result
    }
@router.get("/documents/{document_id}")
def get_document_route(document_id: int):
    result = get_document(document_id)
    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )
    return {
        "message": "Document retrieved successfully",
        "document": result
    }

@router.delete("/documents/{document_id}")
def delete_document_route(document_id: int):
    result = delete_document(document_id)
    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )
    return {
        "message": "Document deleted successfully",
        "document": result
    }

