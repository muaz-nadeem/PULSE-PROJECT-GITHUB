from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routers import auth, tasks, habits, goals, focus_sessions, analytics, users, distractions, challenges, team, notifications, time_blocks, sounds, reports

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Pulse API",
    description="Productivity and Focus Management API",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],  # Add your frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(tasks.router, prefix="/api/tasks", tags=["Tasks"])
app.include_router(habits.router, prefix="/api/habits", tags=["Habits"])
app.include_router(goals.router, prefix="/api/goals", tags=["Goals"])
app.include_router(focus_sessions.router, prefix="/api/focus-sessions", tags=["Focus Sessions"])
app.include_router(distractions.router, prefix="/api/distractions", tags=["Distractions"])
app.include_router(challenges.router, prefix="/api/challenges", tags=["Challenges"])
app.include_router(team.router, prefix="/api/team", tags=["Team"])
app.include_router(notifications.router, prefix="/api/notifications", tags=["Notifications"])
app.include_router(time_blocks.router, prefix="/api/time-blocks", tags=["Time Blocks"])
app.include_router(sounds.router, prefix="/api/sounds", tags=["Focus Sounds"])
app.include_router(reports.router, prefix="/api/reports", tags=["Reports"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])

@app.get("/")
async def root():
    return {"message": "Pulse API is running", "version": "1.0.0"}

@app.get("/api/health")
async def health_check():
    return {"status": "healthy"}


