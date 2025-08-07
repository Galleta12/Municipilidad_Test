from pydantic import BaseModel
from typing import Optional

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    topic: Optional[str]  # matched trámites category, or null if none
    response: str