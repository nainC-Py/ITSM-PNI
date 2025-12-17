"""
FastAPI application for ITSM CoPilot backend
"""
import os
import uuid
import json
from datetime import datetime, timedelta
from typing import List
from fastapi import FastAPI, HTTPException, Depends, status, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from sqlalchemy.orm import selectinload
from dotenv import load_dotenv

from database import get_db
from models import User, Chat, Message
from schemas import (
    UserCreate, User as UserSchema, Token,
    ChatCreate, ChatUpdate, Chat as ChatSchema,
    MessageCreate, Message as MessageSchema,
    ErrorResponse
)
from auth import (
    authenticate_user, create_access_token, get_current_user,
    get_password_hash, ACCESS_TOKEN_EXPIRE_MINUTES
)
from itsm_service import itsm_service

load_dotenv()

# Create FastAPI application
app = FastAPI(
    title="ITSM CoPilot API",
    description="Backend API for ITSM CoPilot application",
    version="1.0.0"
)

# CORS configuration for development
# TODO: Update allow_origins for production deployment
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # React default port
        "http://localhost:3001",  # Alternative React port
        os.getenv("FRONTEND_URL", "http://localhost:3001")
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler"""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )


# Authentication Endpoints
@app.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
):
    """
    Authenticate user and return JWT token
    
    Accepts form data with:
    - username: user email
    - password: user password
    
    Returns JWT token and user information
    """
    # Authenticate user credentials
    user = await authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Update last login timestamp
    user.last_login = datetime.utcnow()
    await db.commit()
    await db.refresh(user)
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id), "email": user.email},
        expires_delta=access_token_expires
    )
    
    # Return token and user info
    return Token(
        access_token=access_token,
        token_type="bearer",
        user=UserSchema.from_orm(user)
    )


@app.get("/user/me", response_model=UserSchema)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """
    Get current authenticated user information
    
    Requires Authorization: Bearer <token> header
    Returns user details (id, email, created_at, last_login)
    """
    return UserSchema.from_orm(current_user)


# Chat Management Endpoints
@app.get("/chats", response_model=List[ChatSchema])
async def get_chats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all chat sessions for the authenticated user
    
    Returns list of chats ordered by most recently updated
    """
    stmt = (
        select(Chat)
        .where(Chat.user_id == current_user.id)
        .order_by(Chat.updated_at.desc())
    )
    result = await db.execute(stmt)
    chats = result.scalars().all()
    
    return [ChatSchema.from_orm(chat) for chat in chats]


@app.post("/chats", response_model=ChatSchema)
async def create_chat(
    chat_data: ChatCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new chat session
    
    Request body: {"name": "Chat Name"}
    Returns the created chat with timestamps
    """
    # Create new chat
    new_chat = Chat(
        id=uuid.uuid4(),
        user_id=current_user.id,
        name=chat_data.name
    )
    
    db.add(new_chat)
    await db.commit()
    await db.refresh(new_chat)
    
    return ChatSchema.from_orm(new_chat)


@app.put("/chats/{chat_id}", response_model=ChatSchema)
async def update_chat(
    chat_id: uuid.UUID,
    chat_update: ChatUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update chat session (rename)
    
    Request body: {"name": "New Chat Name"}
    Returns updated chat information
    """
    # Check if chat exists and belongs to user
    stmt = select(Chat).where(Chat.id == chat_id, Chat.user_id == current_user.id)
    result = await db.execute(stmt)
    chat = result.scalar_one_or_none()
    
    if not chat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat not found"
        )
    
    # Update chat name
    chat.name = chat_update.name
    chat.updated_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(chat)
    
    return ChatSchema.from_orm(chat)


@app.delete("/chats/{chat_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chat(
    chat_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a chat session
    
    Returns HTTP 204 No Content on success
    """
    # Check if chat exists and belongs to user
    stmt = select(Chat).where(Chat.id == chat_id, Chat.user_id == current_user.id)
    result = await db.execute(stmt)
    chat = result.scalar_one_or_none()
    
    if not chat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat not found"
        )
    
    # Delete chat (messages will be cascade deleted)
    await db.delete(chat)
    await db.commit()


# Message Endpoints
@app.get("/chats/{chat_id}/messages", response_model=List[MessageSchema])
async def get_messages(
    chat_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all messages for a specific chat
    
    Returns messages ordered by timestamp (oldest first)
    """
    # Verify chat belongs to user
    chat_stmt = select(Chat).where(Chat.id == chat_id, Chat.user_id == current_user.id)
    chat_result = await db.execute(chat_stmt)
    chat = chat_result.scalar_one_or_none()
    
    if not chat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat not found"
        )
    
    # Get messages for the chat
    messages_stmt = (
        select(Message)
        .where(Message.chat_id == chat_id)
        .order_by(Message.timestamp.asc())
    )
    messages_result = await db.execute(messages_stmt)
    messages = messages_result.scalars().all()
    
    return [MessageSchema.from_orm(message) for message in messages]


@app.post("/chats/{chat_id}/messages", response_model=MessageSchema)
async def send_message(
    chat_id: uuid.UUID,
    message_data: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Send a message and get assistant response
    
    Process user message and return assistant response
    Supports both text and CSV responses based on query content
    """
    # Verify chat belongs to user
    chat_stmt = select(Chat).where(Chat.id == chat_id, Chat.user_id == current_user.id)
    chat_result = await db.execute(chat_stmt)
    chat = chat_result.scalar_one_or_none()
    
    if not chat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat not found"
        )
    
    # Save user message
    user_message = Message(
        id=uuid.uuid4(),
        chat_id=chat_id,
        role="user",
        content=message_data.content,
        content_type="text"
    )
    db.add(user_message)
    
    # Generate assistant response using ITSM service
    # Note: content_type will always be "text" from the updated itsm_service.py
    assistant_content, content_type = itsm_service.generate_response(message_data.content)
    
    # Create the assistant message - always use "text" content type
    assistant_message = Message(
        id=uuid.uuid4(),
        chat_id=chat_id,
        role="assistant",
        content=assistant_content,
        content_type="text"  # Always use 'text' for the content_type
    )
    
    db.add(assistant_message)
    
    # Update chat timestamp
    chat.updated_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(assistant_message)
    
    return MessageSchema.from_orm(assistant_message)


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.utcnow()}


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "ITSM CoPilot API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn
    
    # Run the application
    uvicorn.run(
        "main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8000)),
        reload=os.getenv("DEBUG", "True").lower() == "true"
    )
