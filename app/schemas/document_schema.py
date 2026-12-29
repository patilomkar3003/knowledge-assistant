from pydantic import BaseModel, Field
from typing import Literal, Annotated, Optional

class DocumentCreate(BaseModel):
    filename: Annotated[str, Field(min_length=1)]
    file_type: Annotated[Literal["pdf", "docx", "txt"],Field(description="Enter the file type: pdf, docx or txt")]
    description: Annotated[Optional[str], Field(default=None)]

class DocumentSearch(BaseModel):
    query: Annotated[str, Field(min_length=1, description="Enter your question")]
    document_id: Annotated[Optional[int], Field(default=None)]
    thread_id: Annotated[Optional[str], Field(default=None)]

    
    
