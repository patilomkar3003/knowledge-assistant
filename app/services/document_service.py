documents_db = {}
next_document_id = 1

def create_document(document):
    global next_document_id
    
    document_id = next_document_id
    next_document_id += 1

    documents_db[document_id] = document

    return {
        "document_id": document_id,
        **document
    }

def get_all_documents():
    return documents_db

def get_document(document_id):
    if document_id in documents_db:
        return documents_db[document_id]
    return None

def delete_document(document_id):
    if document_id in documents_db:
        deleted_document = documents_db.pop(document_id)
        return deleted_document
    return None

    