from fastapi import APIRouter,HTTPException
from fastapi import UploadFile, File
import zipfile
import io
from app.schemas.document_schema import DocumentCreate
from app.services.document_service import create_document
from app.services.document_service import get_all_documents
from app.services.document_service import get_document
from app.services.document_service import delete_document
from app.services.document_processor import process_document
from app.services.vector_db_service import store_chunks
from app.schemas.document_schema import DocumentSearch
from app.services.embedding_service import generate_query_embedding
from app.services.vector_db_service import search_similar_chunks

from app.services.vector_db_service import delete_document_chunks


import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


from groq import APIConnectionError, APITimeoutError, RateLimitError, AuthenticationError
from httpx import ConnectError, TimeoutException
from qdrant_client.http.exceptions import ResponseHandlingException


from app.services.hybrid_retrieval import hybrid_search
from app.services.reranking_service import rerank_results


import uuid
from pathlib import Path   #pathlib is python's inbuilt module used to work with file directory paths

UPLOAD_DIR = Path("uploads")    #it just creates a python object representing directory 
UPLOAD_DIR.mkdir(exist_ok=True) #mkdir creates the directory 

ALLOWED_MIME_TYPES = {                   #used in file validation (MIME)
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".txt": "text/plain"
}


from fastapi import Depends
from sqlalchemy.orm import Session
from app.database import get_db


router = APIRouter()
@router.get("/documents")
def get_documents(db: Session = Depends(get_db)):
    result = get_all_documents(db)
    return result

@router.post("/documents")
def create_document_route(
    document: DocumentCreate,
    db: Session = Depends(get_db)
    ):
    result = create_document(db, document.model_dump())

    return {
        "message": "Document created successfully",
        "document": result
    }



@router.get("/documents/{document_id}")
def get_document_route(
    document_id: int,
    db: Session = Depends(get_db)
):
    result = get_document(db, document_id)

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
def delete_document_route(
    document_id: int,
    db: Session = Depends(get_db)
):
    result = delete_document(db, document_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )
    return {
        "message": "Document deleted successfully",
        "document": result
    }


@router.post("/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)):

    allowed_extensions = {".pdf", ".docx", ".txt"}    #extension validation
    extension = Path(file.filename).suffix.lower()
    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file format"
        )

    expected_mime = ALLOWED_MIME_TYPES[extension]

    if file.content_type != expected_mime:
        raise HTTPException(
            status_code=400,
            detail="Invalid file MIME type"
        )
        
    contents = await file.read()

    if len(contents) == 0:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    file_signature = contents[:5]
    if extension == ".pdf" and file_signature != b"%PDF-":
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file content"
    )

    print("Extension:", extension)
    print("MIME:", file.content_type)
    print("First 10 bytes:", contents[:10])
    print("Is ZIP:", zipfile.is_zipfile(io.BytesIO(contents)))
    if extension == ".docx":
        try:
            with zipfile.ZipFile(io.BytesIO(contents)) as docx_file:
                if "word/document.xml" not in docx_file.namelist():
                    raise HTTPException(
                        status_code=400,
                        detail="Invalid DOCX file content"
                    )
        except zipfile.BadZipFile:
            raise HTTPException(
                status_code=400,
                detail="Invalid DOCX file content"
            )

    if extension == ".txt":
        try:
            contents.decode("utf-8")
        except UnicodeDecodeError:
            raise HTTPException(
                status_code=400,
                detail="Invalid TXT file content"
            )    

    unique_filename = f"{uuid.uuid4()}_{file.filename}"
    file_path = UPLOAD_DIR / unique_filename   # / is used to join two paths in pathlib
    with open(file_path, "wb") as f:
        f.write(contents)

    document = {
        "filename": file.filename,
        "stored_filename": unique_filename,
        "file_type": extension,
        "file_path": str(file_path),
        "file_size": len(contents)
    }
    # Store metadata in PostgreSQL using service layer
    result = create_document(db, document)

    # Extract text from uploaded document
    chunk_data, embeddings = process_document(str(file_path), result.document_id, file.filename)

    store_chunks(chunk_data, embeddings)



    return {
    "message": "Document uploaded and processed successfully",
    "document": result,
    "total_chunks": len(chunk_data),
    "chunks": chunk_data
}

prompt_template = ChatPromptTemplate.from_messages([
    (
        "system",
        """You are an enterprise knowledge assistant.
        Answer only using the provided context.
        1. Context-based answers: Every factual claim must be supported by the provided context.
        2. Abstention: If the context doesn't contain enough information, say: "I don't have enough information in the provided documents."
        3. No assumptions: Don't use outside knowledge or infer missing details.
        4. Conflicting information: If retrieved documents disagree, explain the conflict and identify the sources rather than arbitrarily choosing one.
        5. Do not merge conflicting values into a single answer or assume which document is newer unless the context explicitly establishes that."""
    ),
    (
        "human",
        "Context:\n{context}\n\nQuestion:\n{question}"
    )
])

@router.post("/documents/search")
def search_documents(search_request: DocumentSearch):

    try:
        # Stage 1: Hybrid retrieval
        results = hybrid_search(
            search_request.query,
            candidate_k=10,
            document_id=search_request.document_id
        )

        # Stage 2: Cross-Encoder reranking
        reranked_results = rerank_results(
            search_request.query,
            results,
            top_k=3
        )

    except ResponseHandlingException:
        raise HTTPException(
            status_code=503,
            detail="Unable to connect to the vector database"
        )

    except TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="Vector database request timed out"
        )

    retrieved_chunks = []
    retrieved_sources = []

    for result in reranked_results:

        chunk_text = result["text"]

        filename = result["metadata"]["filename"]
        document_id = result["metadata"]["document_id"]
        chunk_number = result["metadata"]["chunk_number"]

        score = result["rerank_score"]

        retrieved_source = {
            "filename": filename,
            "document_id": document_id,
            "chunk_number": chunk_number,
            "score": score,
            "rrf_score": result["rrf_score"]
        }

        retrieved_sources.append(retrieved_source)
        retrieved_chunks.append(chunk_text)

    retrieved_context = "\n\n".join(retrieved_chunks)


    if not retrieved_chunks:
        return {
            "query": search_request.query,
            "document_id": search_request.document_id,
            "total_results": 0,
            "answer": "I don't have enough information in the provided documents, no llm invike"
        }

    
    load_dotenv()
    llm = ChatGroq(
        model="openai/gpt-oss-120b",
        temperature=0,
        groq_api_key=os.getenv("GROQ_API_KEY")
    )

    chain = prompt_template | llm | StrOutputParser()

    try:
        generated_answer = chain.invoke({
            "context": retrieved_context,
            "question": search_request.query
        })
    


    except APITimeoutError:
        raise HTTPException(
            status_code=504,
            detail="LLM request timed out"
        )

    except APIConnectionError:
        raise HTTPException(
            status_code=503,
            detail="Unable to connect to the LLM service"
        )

    except RateLimitError:
        raise HTTPException(
            status_code=429,
            detail="LLM rate limit exceeded. Please try again later."
        )

    except AuthenticationError:
        raise HTTPException(
            status_code=500,
            detail="LLM authentication configuration error"
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while generating the answer"
        )

    
    return{
        "query": search_request.query,
        "document_id": search_request.document_id,
        "answer":generated_answer,
        "retrieved_sources": retrieved_sources,
        "total_results": len(retrieved_sources)
    }
