# ITSM CoPilot UI

A comprehensive React front-end for the ITSM CoPilot chatbot system. This application provides user authentication, chat history management, and advanced data visualization capabilities for CSV responses.

## Features

### 🔐 Authentication
- JWT-based user authentication
- Secure login/logout functionality
- Automatic token refresh and validation
- Protected routes with authentication guards

### 💬 Chat Interface
- Real-time chat with AI assistant
- Chat history management with rename functionality
- Optimistic UI updates for smooth user experience
- Message persistence and retrieval

### 📊 Data Visualization
- Interactive data tables with TanStack Table
- Multi-column sorting and filtering
- Global search across all data
- CSV export functionality
- Chart generation for data visualization
- Responsive design for mobile and desktop

### 🎨 Modern UI/UX
- Material-UI component library
- Responsive design
- Dark/light theme support
- Intuitive navigation and layout

## Technology Stack

- **React 18** - Modern React with functional components and hooks
- **TypeScript** - Type-safe development
- **Material-UI** - Component library and theming
- **TanStack Table** - Advanced data grid with sorting/filtering
- **Recharts** - Data visualization and charting
- **React Router** - Client-side routing
- **Axios** - HTTP client for API communication
- **Papaparse** - CSV parsing and manipulation
- **JWT Decode** - JWT token handling

## Prerequisites

- Node.js (v16 or higher)
- npm or yarn
- FastAPI backend running on port 8000

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ITSM-CoPilot-UI
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Configure environment variables**
   
   Copy the `.env` file and update the values:
   ```bash
   cp .env.example .env
   ```
   
   Update the following variables in `.env`:
   ```
   REACT_APP_API_BASE_URL=http://localhost:8000
   REACT_APP_JWT_SECRET=your-jwt-secret-key
   ```

4. **Start the development server**
   ```bash
   npm start
   ```

   The application will open at `http://localhost:3000`

## Backend Requirements

This frontend expects a FastAPI backend with the following endpoints:

### Authentication
- `POST /login` - User authentication
- `GET /user/me` - Get current user details

### Chat Management
- `GET /chats` - Get user's chat sessions
- `POST /chats` - Create new chat session
- `PUT /chats/{chat_id}` - Update chat (rename)
- `DELETE /chats/{chat_id}` - Delete chat session

### Messages
- `GET /chats/{chat_id}/messages` - Get chat messages
- `POST /chats/{chat_id}/messages` - Send message and get response

### Database Schema

The backend should implement these database tables:

```sql
-- Users table
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP
);

-- Chats table
CREATE TABLE chats (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id),
    name VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Messages table
CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    chat_id UUID NOT NULL REFERENCES chats(id),
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    content_type VARCHAR(20) NOT NULL CHECK (content_type IN ('text', 'csv')),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Project Structure

```
src/
├── components/           # React components
│   ├── ChatInterface.tsx # Main chat interface
│   ├── ChatPage.tsx     # Chat page layout
│   ├── ChatSidebar.tsx  # Chat history sidebar
│   ├── DataTable.tsx    # CSV data visualization
│   ├── MessageItem.tsx  # Individual message component
│   ├── PrivateRoute.tsx # Route protection
│   └── SignIn.tsx       # Authentication form
├── contexts/            # React context providers
│   ├── AuthContext.tsx  # Authentication state
│   └── ChatContext.tsx  # Chat state management
├── services/            # API services
│   └── api.ts          # HTTP client and API calls
├── types/              # TypeScript type definitions
│   └── index.ts        # Shared interfaces
├── App.tsx             # Main application component
├── index.tsx           # Application entry point
└── index.css           # Global styles
```

## Key Features Implementation

### Chat History with Rename
- Double-click any chat name to rename
- Right-click for context menu options
- Search functionality to filter chats
- Automatic sorting by last updated

### Advanced Data Tables
- **Multi-column sorting**: Click column headers, hold Shift for multi-sort
- **Global search**: Search across all table data
- **Column filters**: Click filter icon in headers
- **Export**: Download filtered data as CSV
- **Visualization**: Generate charts from table data

### Message Types
- **Text messages**: Standard chat messages
- **CSV responses**: Automatically parsed and displayed as interactive tables
- **Mixed content**: Support for responses containing both text and CSV

### Responsive Design
- Mobile-optimized interface
- Collapsible sidebar on small screens
- Touch-friendly controls
- Adaptive table layouts

## Development

### Available Scripts

- `npm start` - Start development server
- `npm build` - Build for production
- `npm test` - Run test suite
- `npm run eject` - Eject from Create React App

### Environment Variables

- `REACT_APP_API_BASE_URL` - FastAPI backend URL
- `REACT_APP_JWT_SECRET` - JWT secret for token validation

### Code Style

This project uses TypeScript with strict type checking. Key conventions:

- Functional components with hooks
- TypeScript interfaces for all props and state
- Material-UI sx prop for styling
- Async/await for API calls
- Error boundaries for error handling

## Deployment

### Build for Production

```bash
npm run build
```

The build folder contains the optimized production build.

### Deploy to Static Hosting

The built application can be deployed to any static hosting service:

- **Netlify**: Connect GitHub repo for automatic deployments
- **Vercel**: Deploy with zero configuration
- **AWS S3 + CloudFront**: Host static files with CDN
- **Firebase Hosting**: Google's static hosting solution

### Environment Configuration

For production deployment, update `.env.production`:

```
REACT_APP_API_BASE_URL=https://your-api-domain.com
REACT_APP_JWT_SECRET=your-production-jwt-secret
```

## Security Considerations

- JWT tokens stored in localStorage (consider httpOnly cookies for production)
- API calls include automatic token refresh
- Protected routes prevent unauthorized access
- Input validation and XSS protection
- CORS configuration required on backend

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Create an issue in the GitHub repository
- Check the documentation for common solutions
- Review the FastAPI backend integration guide
