# TechPrep AI - Technical Interview Preparation Portal

## Overview

TechPrep AI is a centralized technical interview preparation portal designed for software engineers, AI engineers, and system designers. The platform provides a comprehensive repository of interview questions, coding exercises, system design scenarios, and progress tracking tools.

## Features

### Core Features

- **User Authentication**: Secure JWT-based authentication with Argon2 password hashing
- **Role-Based Access Control**: Admin and Learner roles with different permissions
- **Question Bank**: Comprehensive interview questions with multiple difficulty levels
- **Progress Tracking**: Track your learning progress through questions and topics
- **Bookmarking**: Bookmark questions for later review
- **Personal Notes**: Add private notes to questions
- **Practice Tests**: Take practice sessions with scoring and feedback

### Technology Categories

- Python Engineer
- AI Engineer
- Generative AI Engineer
- RAG Engineer
- LangChain
- LangGraph

### Question Types

- Theoretical questions
- Coding exercises
- Scenario-based questions
- System design problems
- Debugging challenges
- Multiple choice questions
- Project experience questions

### Difficulty Levels

- Beginner
- Intermediate
- Advanced
- Expert

## Architecture

### Backend

- FastAPI framework with Python 3.12
- SQLAlchemy 2.x ORM with PostgreSQL
- Psycopg2 driver for database connectivity
- Alembic for database migrations
- JWT authentication with short-lived access tokens
- Argon2 password hashing
- Refresh token rotation via HttpOnly cookies

### Frontend

- React with Vite build tool
- TypeScript for type safety
- Tailwind CSS for styling
- shadcn/ui component library
- React Router for navigation
- TanStack Query for server state management
- React Hook Form for form validation
- Zod for schema validation
- Monaco Editor for code editing
- Recharts for data visualization
- Lucide React icons

## Getting Started

### Prerequisites

- Python 3.12
- Node.js 18+ and npm
- PostgreSQL 15+
- Docker (optional, for containerized deployment)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/techprep-ai.git
   cd techprep-ai
   ```

2. **Backend setup**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Database setup**
   ```bash
   # Start PostgreSQL
   # Create the database
   createdb techprep_ai
   
   # Run migrations
   alemic upgrade head
   ```

4. **Frontend setup**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

5. **Run the application**
   ```bash
   # Start backend
   uvicorn backend.main:app --reload
   
   # Start frontend (in separate terminal)
   npm run dev
   ```

### Docker Deployment

```bash
docker-compose up -d
```

Access the application at:
- API: http://localhost:8000/v1
- Documentation: http://localhost:8000/api/docs
- Frontend: http://localhost:3000

## API Documentation

The API is documented using OpenAPI/Swagger. Access the interactive documentation at:
- `/api/docs` - Swagger UI
- `/api/redoc` - ReDoc

Key endpoints include:
- `/v1/auth/` - Authentication (register, login, logout, refresh)
- `/v1/users/` - User management
- `/v1/technologies/` - Technology management
- `/v1/categories/` - Category management
- `/v1/topics/` - Topic management
- `/v1/questions/` - Question management
- `/v1/bookmarks/` - Bookmark management
- `/v1/progress/` - Progress tracking
- `/v1/notes/` - User notes

## Contributing

1. Fork the repository
2. Create a feature branch
3. Implement your feature
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License.