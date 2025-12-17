"""
Pydantic schemas for request/response validation
"""
from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field


# User Schemas
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6)


class User(BaseModel):
    id: UUID
    email: str
    created_at: datetime
    last_login: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserInDB(User):
    password_hash: str
    is_active: bool


# Chat Schemas
class ChatCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)


class ChatUpdate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)


class Chat(BaseModel):
    id: UUID
    user_id: UUID
    name: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Message Schemas
class MessageCreate(BaseModel):
    content: str = Field(..., min_length=1)


class Message(BaseModel):
    id: UUID
    chat_id: UUID
    role: str
    content: str  # Can be a JSON string for combined content types
    content_type: str  # Currently only "text" is supported in the database
    timestamp: datetime

    class Config:
        from_attributes = True
        
    @property
    def parsed_content(self):
        """
        Try to parse content as JSON if it might be a JSON string,
        otherwise return it directly
        """
        try:
            # Try to detect if the content is a JSON string (from combined content)
            import json
            if self.content.startswith('{') and self.content.endswith('}'):
                return json.loads(self.content)
            return self.content
        except:
            return self.content


# Authentication Schemas
class Token(BaseModel):
    access_token: str
    token_type: str
    user: User


class TokenData(BaseModel):
    email: Optional[str] = None
    user_id: Optional[str] = None


# Error Schemas
class ErrorResponse(BaseModel):
    detail: str
    status_code: int
