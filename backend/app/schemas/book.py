from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum
from datetime import datetime

class BookState(str, Enum):
    AVAILABLE = "Available"
    REQUESTED = "Requested"
    LENT = "Lent"
    UNAVAILABLE = "Unavailable"

class BookCreate(BaseModel):
    title: str = Field(..., min_length=1)
    author: str = Field(..., min_length=1)
    genre: str = Field(..., min_length=1)
    cover_url: str = ""

class BookUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    genre: Optional[str] = None
    cover_url: Optional[str] = None
    status: Optional[BookState] = None

class BookResponse(BaseModel):
    id: str
    title: str
    author: str
    genre: str
    cover_url: str
    status: BookState
    owner_id: str
    owner_name: Optional[str] = None
    owner_email: Optional[str] = None
    borrower_id: Optional[str] = None
    borrower_name: Optional[str] = None
    borrower_email: Optional[str] = None
    created_at: datetime
    updated_at: datetime
