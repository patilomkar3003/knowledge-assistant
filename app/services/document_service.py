
from app.document_model import Document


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
        db.delete(document)
        db.commit()
        return document
    return None

    