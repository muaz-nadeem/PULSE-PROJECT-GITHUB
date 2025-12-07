# Backend Setup Guide

## Environment Variables

Create a `.env` file in the `backend` directory with:

```env
# Database
DATABASE_URL=sqlite:///./pulse.db
# For PostgreSQL: postgresql://user:password@localhost/pulse

# JWT Secret Key (generate a random string)
SECRET_KEY=your-secret-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS Origins (comma-separated)
CORS_ORIGINS=http://localhost:3000,http://localhost:3001
```

## Quick Start

1. Install dependencies:
```bash
cd backend
pip install -r requirements.txt
```

2. Create `.env` file (copy from above)

3. Run the server:
```bash
python run.py
# OR
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

4. Access API docs:
- http://localhost:8000/api/docs


