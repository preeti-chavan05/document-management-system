from datetime import datetime
from pydantic import BaseModel, ConfigDict


class DocumentOut(BaseModel):
    id: int
    original_filename: str
    content_type: str | None
    file_size: int
    status: str
    uploaded_by: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
