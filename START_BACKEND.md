# How to Start the Backend Server

## Quick Start

1. **Open a new terminal/command prompt**

2. **Navigate to backend folder:**
```bash
cd backend
```

3. **Start the server:**
```bash
python run.py
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

4. **Keep this terminal open** - the server needs to keep running!

5. **In a separate terminal, start the frontend:**
```bash
npm run dev
```

## Alternative: Use the batch file

Double-click `backend/start-server.bat` or run:
```bash
cd backend
start-server.bat
```

## Verify Backend is Running

Open your browser and go to:
- http://localhost:8000/api/health
- Should show: `{"status": "healthy"}`

Or check API docs:
- http://localhost:8000/api/docs

## Important Notes

- **Keep the backend terminal open** - closing it stops the server
- The backend must be running before you can sign up/login
- Port 8000 must be available (not used by another app)


