# Quick Start Guide

## Backend Setup (Port 8000)

1. **Navigate to backend directory:**
```bash
cd backend
```

2. **Create `.env` file** (already created for you):
```env
DATABASE_URL=sqlite:///./pulse.db
SECRET_KEY=pulse-secret-key-change-this-in-production-2024
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
CORS_ORIGINS=http://localhost:3000,http://localhost:3001
```

3. **Install dependencies** (if not done):
```bash
pip install -r requirements.txt
```

4. **Start the backend server:**
```bash
python run.py
```

The backend will run on **http://localhost:8000** by default.

## Frontend Setup

1. **Create `.env.local` file** in the project root (already created):
```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

2. **Start the frontend:**
```bash
npm run dev
```

The frontend will run on **http://localhost:3000** by default.

## Verify Everything Works

1. **Check backend:** Open http://localhost:8000/api/health
   - Should return: `{"status": "healthy"}`

2. **Check API docs:** Open http://localhost:8000/api/docs
   - Should show Swagger UI

3. **Test signup:** Go to http://localhost:3000 and try to register

## Changing Ports

### To change backend port (default: 8000):
Edit `backend/run.py`:
```python
uvicorn.run(
    "app.main:app",
    host="0.0.0.0",
    port=8001,  # Change this
    reload=True
)
```

Then update `.env.local`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8001/api
```

### To change frontend port (default: 3000):
```bash
npm run dev -- -p 3001
```

Then update `backend/.env`:
```env
CORS_ORIGINS=http://localhost:3001
```


