#this file is used for PDF, DOCX and TXT text extraction 
from pathlib import Path
from pypdf import PdfReader
from docx import Document


from app.services.text_cleaner import clean_text
from app.services.text_splitter import split_text_into_chunks
from app.services.embedding_service import generate_embeddings


def extract_pdf(file_path):

    reader = PdfReader(file_path)

    all_text = []

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            all_text.append(page_text)

    return "\n".join(all_text)

def extract_docx(file_path):

    doc = Document(file_path)

    paragraph_text = []

    for paragraph in doc.paragraphs:
        if paragraph.text.strip():
            paragraph_text.append(paragraph.text)

    table_text = []

    for table in doc.tables:
        for row in table.rows:
            row_data = []

            for cell in row.cells:
                row_data.append(cell.text)

            table_text.append(" | ".join(row_data))

    full_text = "\n".join(paragraph_text + table_text)

    return full_text

def extract_txt(file_path):

    with open(file_path, "r", encoding="utf-8") as file:
        text = file.read()

    return text

def process_document(file_path, document_id, filename):
    extension = Path(file_path).suffix.lower()

    if extension == ".pdf":
        raw_text= extract_pdf(file_path)

    elif extension == ".docx":
        raw_text= extract_docx(file_path)

    elif extension == ".txt":
        raw_text= extract_txt(file_path)

    else:
        raise ValueError("Unsupported document format")

    cleaned_text = clean_text(raw_text)

    chunk_data = split_text_into_chunks(
    cleaned_text,
    document_id=document_id,
    filename=filename)

    embeddings=generate_embeddings(chunk_data)

    return chunk_data,embeddings
    