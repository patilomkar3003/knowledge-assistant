#This file will handle two responsibilities:
#1. Split cleaned text using LangChain.
#2. Attach metadata to every chunk.


from langchain_text_splitters import RecursiveCharacterTextSplitter
def split_text_into_chunks(text, document_id, filename):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n\n", "\n", " ", ""],
        length_function=len)

    chunks = splitter.split_text(text)
    chunk_data = []
    for i, chunk in enumerate(chunks, start=1):
        chunk_info = {"text": chunk,
                    "document_id": document_id,
                    "filename": filename,
                    "chunk_number": i}
        
        chunk_data.append(chunk_info)
    return chunk_data
    


    