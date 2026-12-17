from app.document_model import Document
from app.services.vector_db_service import delete_document_chunks
from pathlib import Path


def create_document(db, document):
    new_document = Document(**document)

    db.add(new_document)
    db.commit()
    db.refresh(new_document)

    return new_document

def get_all_documents(db):
    return db.query(Document).all()


def get_document(db, document_id):
    return db.query(Document).filter(
        Document.document_id == document_id
    ).first()

def delete_document(db, document_id):
    document = get_document(db, document_id)

    if document:
        delete_document_chunks(document.document_id)
        
        file_path = Path(document.file_path)
        if file_path.exists():
            file_path.unlink()

        db.delete(document)
        db.commit()
        return document
    return None

    