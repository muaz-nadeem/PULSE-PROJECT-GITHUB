# Troubleshooting Guide

## "Failed to fetch" Error

If you see "Failed to fetch" when trying to sign up or login:

### 1. Check if Backend is Running

Open a new terminal and run:
```bash
cd backend
python run.py
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 2. Test Backend Connection

Open your browser and go to:
- http://localhost:8000/api/health
- Should return: `{"status": "healthy"}`

Or check API docs:
- http://localhost:8000/api/docs

### 3. Check CORS Configuration

Make sure your frontend is running on:
- http://localhost:3000 (default Next.js port)

The backend CORS is configured for:
- http://localhost:3000
- http://localhost:3001

### 4. Verify Environment Variables

Make sure `.env.local` exists in the project root:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

### 5. Check Browser Console

Open browser DevTools (F12) and check:
- Network tab for failed requests
- Console tab for error messages

## Common Issues

### Backend Not Starting
- Make sure Python is installed
- Make sure all dependencies are installed: `pip install -r requirements.txt`
- Check if port 8000 is already in use

### Database Issues
- The database file `pulse.db` should be created automatically
- If you see database errors, delete `pulse.db` and restart the server

### Port Conflicts
- If port 8000 is busy, change it in `backend/run.py`
- Update `NEXT_PUBLIC_API_URL` in `.env.local` to match

## Quick Test

1. Start backend: `cd backend && python run.py`
2. Start frontend: `npm run dev`
3. Try to register a new user
4. Check backend terminal for any errors


