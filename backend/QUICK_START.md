# Quick Start Guide

## Windows (PowerShell)

1. **Activate virtual environment:**
```powershell
.\venv\Scripts\Activate.ps1
```

If you get an execution policy error, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

2. **Install dependencies:**
```powershell
pip install -r requirements.txt
```

3. **Create .env file:**
Create a `.env` file in the `backend` directory:
```env
DATABASE_URL=sqlite:///./pulse.db
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
CORS_ORIGINS=http://localhost:3000,http://localhost:3001
```

4. **Run the server:**
```powershell
python run.py
```

The API will be available at: http://localhost:8000
API Documentation: http://localhost:8000/api/docs

## Alternative: Use the IDE's "Create" button

If your IDE (VS Code/Cursor) is prompting you to create a virtual environment, click "Create" and it will handle the setup automatically.


