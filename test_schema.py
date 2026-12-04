"""from pydantic import BaseModel, Field
from typing import Literal, Annotated, Optional

class DocumentCreate(BaseModel):
    filename: Annotated[str, Field(min_length=1)]
    file_type: Annotated[Literal["pdf", "docx", "txt"],Field(description="Enter the file type: pdf, docx or txt")]
    description: Annotated[Optional[str], Field(default=None)]

test_data=DocumentCreate(
    filename='abc.pdf',
    file_type='mp4'
    )

print(test_data.filename)"""


