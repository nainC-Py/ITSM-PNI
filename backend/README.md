# ITSM CoPilot FastAPI Backend

A comprehensive FastAPI backend for the ITSM CoPilot application providing authentication, chat management, and intelligent ITSM responses.

## Features

### 🔐 Authentication
- JWT-based authentication with Bearer tokens
- Secure password hashing using bcrypt
- Token validation and user session management
- Form-based login endpoint

### 💬 Chat Management
- Create, read, update, and delete chat sessions
- User-specific chat isolation
- Automatic timestamp management
- Chat history tracking

### 🤖 ITSM Assistant
- Intelligent query analysis for response type determination
- Support for both text and CSV responses
- Simulated ITSM data (tickets, assets, statistics)
- Contextual responses based on query content

### 📊 Data Responses
- **Text responses**: Markdown-formatted assistance
- **CSV responses**: Structured data tables for:
  - IT tickets and incidents
  - Asset inventories
  - System statistics and reports

## Quick Start

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Database Setup

Create a PostgreSQL database and update the `.env` file:

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your database credentials
DATABASE_URL=postgresql://username:password@localhost:5432/itsm_copilot
DATABASE_URL_ASYNC=postgresql+asyncpg://username:password@localhost:5432/itsm_copilot
```

### 3. Initialize Database

```bash
python init_db.py
```

This will:
- Create all required tables
- Set up database triggers
- Create a sample user: `admin@example.com` / `password123`

### 4. Run the Server

```bash
# Development mode with auto-reload
python main.py

# Or using uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## API Endpoints

### Authentication

#### POST /login
Login with email and password (form data).

**Request:**
```bash
curl -X POST "http://localhost:8000/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@example.com&password=password123"
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "uuid",
    "email": "admin@example.com",
    "created_at": "2024-01-01T00:00:00Z",
    "last_login": "2024-01-01T12:00:00Z"
  }
}
```

#### GET /user/me
Get current user information.

**Request:**
```bash
curl -X GET "http://localhost:8000/user/me" \
  -H "Authorization: Bearer <your-token>"
```

### Chat Management

#### GET /chats
Get all chats for the authenticated user.

#### POST /chats
Create a new chat session.

**Request:**
```json
{
  "name": "IT Support Chat"
}
```

#### PUT /chats/{chat_id}
Rename a chat session.

#### DELETE /chats/{chat_id}
Delete a chat session.

### Messages

#### GET /chats/{chat_id}/messages
Get all messages for a specific chat.

#### POST /chats/{chat_id}/messages
Send a message and receive assistant response.

**Request:**
```json
{
  "content": "Show me current open tickets"
}
```

**Response (CSV data):**
```json
{
  "id": "uuid",
  "chat_id": "uuid",
  "role": "assistant",
  "content": "ticket_id,title,status,priority,assigned_to,created_date\nTICK-001,\"Network Issues\",Open,High,John Doe,2024-01-01",
  "content_type": "csv",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

## ITSM Query Examples

### Text Responses
- "How can I help you today?"
- "What ITSM services are available?"
- "Explain the ticket workflow process"

### CSV Responses
- "Show me all open tickets"
- "List current IT assets"
- "Display ticket statistics"
- "Get asset inventory report"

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
```

## Configuration

### Environment Variables

```env
# Database Configuration
DATABASE_URL=postgresql://username:password@localhost:5432/itsm_copilot
DATABASE_URL_ASYNC=postgresql+asyncpg://username:password@localhost:5432/itsm_copilot

# JWT Configuration
SECRET_KEY=your-super-secret-jwt-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Application Configuration
DEBUG=True
HOST=0.0.0.0
PORT=8000

# CORS Configuration
FRONTEND_URL=http://localhost:3001
```

### CORS Configuration

The application is configured for development with the React frontend running on port 3001. For production, update the `allow_origins` in `main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-production-domain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Development

### Project Structure

```
backend/
├── main.py              # FastAPI application
├── models.py            # SQLAlchemy models
├── schemas.py           # Pydantic schemas
├── auth.py              # Authentication utilities
├── database.py          # Database configuration
├── itsm_service.py      # ITSM assistant service
├── init_db.py           # Database initialization
├── requirements.txt     # Python dependencies
├── .env                 # Environment variables
└── README.md           # This file
```

### Adding New ITSM Features

To add new ITSM response types, modify `itsm_service.py`:

1. Add new keywords to `analyze_query()`
2. Create new data generation methods
3. Update `generate_response()` logic

Example:
```python
def generate_user_data(self) -> str:
    """Generate CSV data for users"""
    csv_lines = ["user_id,name,email,department,status"]
    # Add user data generation logic
    return "\n".join(csv_lines)
```

## Deployment

### Production Checklist

1. **Environment Variables**
   - Update `SECRET_KEY` with a secure random key
   - Set `DEBUG=False`
   - Configure production database URL
   - Update `FRONTEND_URL` for CORS

2. **Database**
   - Use a production PostgreSQL database
   - Set up proper backup strategies
   - Configure connection pooling

3. **Security**
   - Use HTTPS in production
   - Configure proper firewall rules
   - Set up monitoring and logging

4. **Deployment Options**
   - Docker containerization
   - AWS ECS/Fargate
   - Google Cloud Run
   - Traditional VPS with systemd

### Docker Deployment (Optional)

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Testing

### Manual Testing

1. **Authentication**
   ```bash
   # Login
   curl -X POST "http://localhost:8000/login" \
     -H "Content-Type: application/x-www-form-urlencoded" \
     -d "username=admin@example.com&password=password123"
   ```

2. **Create Chat**
   ```bash
   curl -X POST "http://localhost:8000/chats" \
     -H "Authorization: Bearer <token>" \
     -H "Content-Type: application/json" \
     -d '{"name": "Test Chat"}'
   ```

3. **Send Message**
   ```bash
   curl -X POST "http://localhost:8000/chats/{chat_id}/messages" \
     -H "Authorization: Bearer <token>" \
     -H "Content-Type: application/json" \
     -d '{"content": "Show me open tickets"}'
   ```

## Support

For questions and support:
- Check the API documentation at `/docs`
- Review the health check endpoint at `/health`
- Examine the logs for debugging information

## License

This project is part of the ITSM CoPilot application suite.
