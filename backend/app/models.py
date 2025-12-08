from sqlalchemy import Column, String, Integer, Boolean, DateTime, ForeignKey, Text, Float, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import uuid

def generate_uuid():
    return str(uuid.uuid4())

class User(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    onboarding_completed = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    tasks = relationship("Task", back_populates="user", cascade="all, delete-orphan")
    habits = relationship("Habit", back_populates="user", cascade="all, delete-orphan")
    goals = relationship("Goal", back_populates="user", cascade="all, delete-orphan")
    focus_sessions = relationship("FocusSession", back_populates="user", cascade="all, delete-orphan")
    distractions = relationship("Distraction", back_populates="user", cascade="all, delete-orphan")
    challenges = relationship("Challenge", back_populates="user", cascade="all, delete-orphan")
    time_blocks = relationship("TimeBlock", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")
    user_activities = relationship("UserActivity", back_populates="user", cascade="all, delete-orphan")
    mood_entries = relationship("MoodEntry", back_populates="user", cascade="all, delete-orphan")
    youtube_history = relationship("YouTubeWatchHistory", back_populates="user", cascade="all, delete-orphan")
    deadline_reminders = relationship("DeadlineReminder", back_populates="user", cascade="all, delete-orphan")


class Task(Base):
    __tablename__ = "tasks"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text)
    priority = Column(String, default="medium")  # high, medium, low
    time_estimate = Column(Integer, default=30)  # minutes
    completed = Column(Boolean, default=False)
    category = Column(String)
    due_date = Column(DateTime(timezone=True))
    focus_mode = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    user = relationship("User", back_populates="tasks")

class Habit(Base):
    __tablename__ = "habits"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text)
    frequency = Column(String, default="daily")  # daily, weekly
    color = Column(String, default="#3b82f6")
    current_streak = Column(Integer, default=0)
    longest_streak = Column(Integer, default=0)
    completed_dates = Column(JSON, default=list)  # List of ISO date strings
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", back_populates="habits")

class Goal(Base):
    __tablename__ = "goals"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text)
    category = Column(String)
    target_date = Column(DateTime(timezone=True))
    progress = Column(Integer, default=0)  # 0-100
    status = Column(String, default="active")  # active, completed, paused
    color = Column(String, default="#3b82f6")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    user = relationship("User", back_populates="goals")
    milestones = relationship("Milestone", back_populates="goal", cascade="all, delete-orphan")

class Milestone(Base):
    __tablename__ = "milestones"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    goal_id = Column(String, ForeignKey("goals.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text)
    completed = Column(Boolean, default=False)
    due_date = Column(DateTime(timezone=True))
    completed_date = Column(DateTime(timezone=True))
    order = Column(Integer, default=0)
    
    goal = relationship("Goal", back_populates="milestones")

class FocusSession(Base):
    __tablename__ = "focus_sessions"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    duration = Column(Integer, nullable=False)  # minutes
    completed = Column(Boolean, default=True)
    date = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", back_populates="focus_sessions")

class Distraction(Base):
    __tablename__ = "distractions"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    type = Column(String, nullable=False)  # app, website, notification, etc.
    source = Column(String, nullable=False)
    duration = Column(Integer, default=0)  # minutes
    focus_session_id = Column(String, ForeignKey("focus_sessions.id"))
    notes = Column(Text)
    date = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", back_populates="distractions")

class Challenge(Base):
    __tablename__ = "challenges"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text)
    type = Column(String, default="weekly")  # weekly, monthly
    start_date = Column(DateTime(timezone=True), nullable=False)
    end_date = Column(DateTime(timezone=True), nullable=False)
    target = Column(Integer, nullable=False)
    current = Column(Integer, default=0)
    metric = Column(String, nullable=False)
    reward = Column(Text)
    completed = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", back_populates="challenges")

class TimeBlock(Base):
    __tablename__ = "time_blocks"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    start_time = Column(String, nullable=False)  # HH:mm format
    end_time = Column(String, nullable=False)  # HH:mm format
    date = Column(String, nullable=False)  # YYYY-MM-DD format
    task_id = Column(String, ForeignKey("tasks.id"))
    color = Column(String, default="#3b82f6")
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", back_populates="time_blocks")

class Notification(Base):
    __tablename__ = "notifications"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    type = Column(String, nullable=False)  # reminder, break, celebration, etc.
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    read = Column(Boolean, default=False)
    action_url = Column(String)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", back_populates="notifications")

class TeamMember(Base):
    __tablename__ = "team_members"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    member_email = Column(String, nullable=False)
    member_name = Column(String, nullable=False)
    role = Column(String, default="partner")  # partner, mentor, teammate
    joined_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", foreign_keys=[user_id])

class SharedGoal(Base):
    __tablename__ = "shared_goals"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    goal_id = Column(String, ForeignKey("goals.id"), nullable=False)
    shared_with_user_id = Column(String, ForeignKey("users.id"), nullable=False)
    shared_at = Column(DateTime(timezone=True), server_default=func.now())
    last_viewed = Column(DateTime(timezone=True))

class GroupChallenge(Base):
    __tablename__ = "group_challenges"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    created_by = Column(String, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text)
    start_date = Column(DateTime(timezone=True), nullable=False)
    end_date = Column(DateTime(timezone=True), nullable=False)
    target = Column(Integer, nullable=False)
    metric = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    participants = relationship("GroupChallengeParticipant", back_populates="challenge", cascade="all, delete-orphan")
    leaderboard = relationship("GroupChallengeLeaderboard", back_populates="challenge", cascade="all, delete-orphan")

class GroupChallengeParticipant(Base):
    __tablename__ = "group_challenge_participants"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    challenge_id = Column(String, ForeignKey("group_challenges.id"), nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    joined_at = Column(DateTime(timezone=True), server_default=func.now())
    
    challenge = relationship("GroupChallenge", back_populates="participants")

class GroupChallengeLeaderboard(Base):
    __tablename__ = "group_challenge_leaderboard"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    challenge_id = Column(String, ForeignKey("group_challenges.id"), nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    score = Column(Integer, default=0)
    
    challenge = relationship("GroupChallenge", back_populates="leaderboard")

class UserActivity(Base):
    __tablename__ = "user_activities"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    url = Column(String, nullable=False)
    domain = Column(String, nullable=False)
    title = Column(String)
    start_time = Column(DateTime(timezone=True), nullable=False)
    end_time = Column(DateTime(timezone=True), nullable=False)
    duration_seconds = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", back_populates="user_activities")

class YouTubeWatchHistory(Base):
    __tablename__ = "youtube_watch_history"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    video_title = Column(String, nullable=False)
    video_id = Column(String)
    watch_duration = Column(Integer, default=0)  # seconds
    url = Column(String)
    watched_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", back_populates="youtube_history")

class MoodEntry(Base):
    __tablename__ = "mood_entries"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    mood = Column(String, nullable=False)  # excellent, good, neutral, sad, very-sad
    notes = Column(Text)
    date = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", back_populates="mood_entries")

class DeadlineReminder(Base):
    __tablename__ = "deadline_reminders"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    task_id = Column(String, ForeignKey("tasks.id"), nullable=False)
    reminder_type = Column(String, nullable=False)  # 2_days_before, 1_day_before, day_of
    sent = Column(Boolean, default=False)
    sent_at = Column(DateTime(timezone=True))
    due_date = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", back_populates="deadline_reminders")

