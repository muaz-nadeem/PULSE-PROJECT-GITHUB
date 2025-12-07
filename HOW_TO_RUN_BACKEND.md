# How to Run the Backend

## ✅ Recommended: Use Virtual Environment

**Always use the virtual environment** - it's a Python best practice!

### Option 1: PowerShell (Recommended)

1. Open PowerShell in the `backend` folder
2. Run:
```powershell
.\venv\Scripts\Activate.ps1
python run.py
```

Or use the helper script:
```powershell
.\start-backend.ps1
```

### Option 2: Command Prompt (CMD)

1. Open CMD in the `backend` folder
2. Run:
```cmd
venv\Scripts\activate.bat
python run.py
```

Or use the helper script:
```cmd
start-backend.bat
```

### Option 3: Double-click (Easiest)

Just double-click `start-backend.bat` in the `backend` folder!

## What You'll See

When the server starts successfully, you'll see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

## Verify It's Working

Open in browser:
- http://localhost:8000/api/health → Should return `{"status": "healthy"}`
- http://localhost:8000/api/docs → Should show API documentation

## Why Virtual Environment?

✅ **Isolates dependencies** - No conflicts with other Python projects
✅ **Clean system** - Doesn't pollute your global Python
✅ **Reproducible** - Same environment every time
✅ **Best practice** - Industry standard for Python projects

## Troubleshooting

### If you get "execution policy" error in PowerShell:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### If virtual environment doesn't exist:
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Keep It Running!

- **Keep the terminal open** - Closing it stops the server
- **Don't close the terminal** while using the app
- Run frontend in a **separate terminal**


