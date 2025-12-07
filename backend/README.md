# Pulse Backend API

FastAPI backend for the Pulse productivity application.

## Setup

1. **Install Python dependencies:**
```bash
cd backend
pip install -r requirements.txt
```

2. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with your settings
```

3. **Run the server:**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

## Database

The default setup uses SQLite (`pulse.db`). For production, update `DATABASE_URL` in `.env` to use PostgreSQL.

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login (returns JWT token)
- `GET /api/auth/me` - Get current user info

### Tasks
- `GET /api/tasks` - Get all tasks
- `POST /api/tasks` - Create task
- `GET /api/tasks/{id}` - Get task
- `PUT /api/tasks/{id}` - Update task
- `DELETE /api/tasks/{id}` - Delete task

### Habits
- `GET /api/habits` - Get all habits
- `POST /api/habits` - Create habit
- `PUT /api/habits/{id}` - Update habit
- `DELETE /api/habits/{id}` - Delete habit
- `POST /api/habits/{id}/toggle` - Toggle habit completion

### Goals
- `GET /api/goals` - Get all goals
- `POST /api/goals` - Create goal
- `PUT /api/goals/{id}` - Update goal
- `DELETE /api/goals/{id}` - Delete goal
- `POST /api/goals/{id}/milestones` - Add milestone
- `PUT /api/goals/{id}/milestones/{milestone_id}` - Toggle milestone

### Focus Sessions
- `GET /api/focus-sessions` - Get all sessions
- `POST /api/focus-sessions` - Create session

### Analytics
- `GET /api/analytics` - Get analytics data

### And more...

See the Swagger documentation for complete API reference.

## Authentication

All endpoints (except `/api/auth/register` and `/api/auth/login`) require authentication via JWT token.

Include the token in the Authorization header:
```
Authorization: Bearer <your-token>
```


