from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base, get_db
from app.routers import auth, tasks, habits, goals, focus_sessions, analytics, users, distractions, challenges, team, notifications, time_blocks, sounds, reports
from app.routers import activity_tracking, mood, ai_scheduling, settings
from app.services.deadline_reminder import DeadlineReminderService
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import atexit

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
app.include_router(activity_tracking.router, prefix="/api/activity", tags=["Activity Tracking"])
app.include_router(mood.router, prefix="/api/mood", tags=["Mood Tracking"])
app.include_router(ai_scheduling.router, prefix="/api/ai", tags=["AI Scheduling"])
app.include_router(settings.router, prefix="/api/settings", tags=["Settings"])

@app.get("/")
async def root():
    return {"message": "Pulse API is running", "version": "1.0.0"}

@app.get("/api/health")
async def health_check():
    return {"status": "healthy"}

# Background scheduler for deadline reminders
scheduler = BackgroundScheduler()

def check_deadline_reminders():
    """Background job to check and send deadline reminders"""
    try:
        db_gen = get_db()
        db = next(db_gen)
        try:
            service = DeadlineReminderService(db)
            result = service.process_deadline_reminders()
            print(f"Deadline reminders processed: {result}")
        finally:
            next(db_gen, None)  # Close the database session
    except Exception as e:
        print(f"Error processing deadline reminders: {e}")

# Schedule deadline reminder checks to run daily at 9 AM
scheduler.add_job(
    check_deadline_reminders,
    trigger=CronTrigger(hour=9, minute=0),
    id="deadline_reminders",
    name="Check and send deadline reminders",
    replace_existing=True
)

# Start scheduler
scheduler.start()

# Shutdown scheduler on app exit
atexit.register(lambda: scheduler.shutdown())


