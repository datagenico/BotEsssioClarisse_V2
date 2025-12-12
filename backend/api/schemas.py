"""
Schemas de Pydantic para la API
"""

from pydantic import BaseModel, Field
from typing import Optional, List

class MessageSchema(BaseModel):
    """Schema para un mensaje"""
    content: str = Field(..., min_length=1, max_length=5000)
    role: str = Field(..., description="user o assistant")

class ThreadSchema(BaseModel):
    """Schema para un thread"""
    id: str
    created_at: int

class RunSchema(BaseModel):
    """Schema para un run"""
    id: str
    status: str
    created_at: int
