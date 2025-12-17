# FastAPI Backend Integration Guide

This document outlines the expected API endpoints and data structures for the ITSM CoPilot backend.

## Authentication Endpoints

### POST /login
Login endpoint for user authentication.

**Request Body (Form Data):**
```
username: string (email)
password: string
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "created_at": "2024-01-01T00:00:00Z",
    "last_login": "2024-01-01T12:00:00Z"
  }
}
```

### GET /user/me
Get current authenticated user details.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:**
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "created_at": "2024-01-01T00:00:00Z",
  "last_login": "2024-01-01T12:00:00Z"
}
```

## Chat Management Endpoints

### GET /chats
Get all chat sessions for the authenticated user.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:**
```json
[
  {
    "id": "uuid",
    "user_id": "uuid",
    "name": "IT Support Chat",
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T12:00:00Z"
  }
]
```

### POST /chats
Create a new chat session.

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "name": "New Chat"
}
```

**Response:**
```json
{
  "id": "uuid",
  "user_id": "uuid",
  "name": "New Chat",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### PUT /chats/{chat_id}
Update chat session (rename).

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "name": "Updated Chat Name"
}
```

**Response:**
```json
{
  "id": "uuid",
  "user_id": "uuid",
  "name": "Updated Chat Name",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T12:30:00Z"
}
```

### DELETE /chats/{chat_id}
Delete a chat session.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `204 No Content`

## Message Endpoints

### GET /chats/{chat_id}/messages
Get all messages for a specific chat.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:**
```json
[
  {
    "id": "uuid",
    "chat_id": "uuid",
    "role": "user",
    "content": "What are the current open tickets?",
    "content_type": "text",
    "timestamp": "2024-01-01T12:00:00Z"
  },
  {
    "id": "uuid",
    "chat_id": "uuid",
    "role": "assistant",
    "content": "Here are the current open tickets:",
    "content_type": "text",
    "timestamp": "2024-01-01T12:00:30Z"
  },
  {
    "id": "uuid",
    "chat_id": "uuid",
    "role": "assistant",
    "content": "ticket_id,title,status,priority,assigned_to,created_date\nTICK-001,Network Issues,Open,High,John Doe,2024-01-01\nTICK-002,Software Bug,In Progress,Medium,Jane Smith,2024-01-01",
    "content_type": "csv",
    "timestamp": "2024-01-01T12:00:31Z"
  }
]
```

### POST /chats/{chat_id}/messages
Send a message and get assistant response.

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "content": "Show me ticket statistics"
}
```

**Response:**
```json
{
  "id": "uuid",
  "chat_id": "uuid",
  "role": "assistant",
  "content": "priority,count\nHigh,5\nMedium,12\nLow,8",
  "content_type": "csv",
  "timestamp": "2024-01-01T12:01:00Z"
}
```

## Error Responses

All endpoints should return consistent error responses:

```json
{
  "detail": "Error description",
  "status_code": 400
}
```

Common HTTP status codes:
- `400` - Bad Request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not Found
- `422` - Validation Error
- `500` - Internal Server Error

## JWT Token Format

JWT tokens should include these claims:

```json
{
  "sub": "user_id",
  "email": "user@example.com",
  "exp": 1704067200,
  "iat": 1704063600
}
```

## CSV Response Format

When returning CSV data, the assistant should:

1. Set `content_type` to `"csv"`
2. Include CSV data in the `content` field
3. Use proper CSV formatting with headers
4. Escape special characters as needed

Example CSV content:
```csv
ticket_id,title,status,priority,assigned_to,created_date
TICK-001,"Network Issues in Building A",Open,High,John Doe,2024-01-01
TICK-002,"Software Bug in CRM",In Progress,Medium,Jane Smith,2024-01-01
TICK-003,"Hardware Replacement Request",Closed,Low,Bob Johnson,2024-01-01
```

## Database Schema

### Users Table
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

CREATE INDEX idx_users_email ON users(email);
```

### Chats Table
```sql
CREATE TABLE chats (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_chats_user_id ON chats(user_id);
CREATE INDEX idx_chats_updated_at ON chats(updated_at DESC);
```

### Messages Table
```sql
CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    chat_id UUID NOT NULL REFERENCES chats(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    content_type VARCHAR(20) NOT NULL CHECK (content_type IN ('text', 'csv')),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_messages_chat_id ON messages(chat_id);
CREATE INDEX idx_messages_timestamp ON messages(timestamp);
```

### Triggers for Updated Timestamp
```sql
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_chats_updated_at 
    BEFORE UPDATE ON chats 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();
```

## CORS Configuration

For development, ensure CORS is configured to allow requests from `http://localhost:3000`:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

For production, update the origins list with your deployed frontend URL.

## Sample FastAPI Implementation

```python
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import jwt
from datetime import datetime, timedelta
from typing import List, Optional

app = FastAPI(title="ITSM CoPilot API")

# Models
class UserCreate(BaseModel):
    email: str
    password: str

class User(BaseModel):
    id: str
    email: str
    created_at: datetime
    last_login: Optional[datetime]

class ChatCreate(BaseModel):
    name: str

class Chat(BaseModel):
    id: str
    user_id: str
    name: str
    created_at: datetime
    updated_at: datetime

class MessageCreate(BaseModel):
    content: str

class Message(BaseModel):
    id: str
    chat_id: str
    role: str
    content: str
    content_type: str
    timestamp: datetime

# Authentication
security = HTTPBearer()

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        # Fetch user from database
        return user_id
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Endpoints
@app.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    # Implement login logic
    pass

@app.get("/user/me")
async def get_current_user_info(current_user: str = Depends(get_current_user)):
    # Return user information
    pass

@app.get("/chats", response_model=List[Chat])
async def get_chats(current_user: str = Depends(get_current_user)):
    # Return user's chats
    pass

@app.post("/chats", response_model=Chat)
async def create_chat(chat: ChatCreate, current_user: str = Depends(get_current_user)):
    # Create new chat
    pass

@app.get("/chats/{chat_id}/messages", response_model=List[Message])
async def get_messages(chat_id: str, current_user: str = Depends(get_current_user)):
    # Return chat messages
    pass

@app.post("/chats/{chat_id}/messages", response_model=Message)
async def send_message(chat_id: str, message: MessageCreate, current_user: str = Depends(get_current_user)):
    # Process message and return assistant response
    pass
```

This integration guide provides the complete API specification needed for the React frontend to work properly with a FastAPI backend.
