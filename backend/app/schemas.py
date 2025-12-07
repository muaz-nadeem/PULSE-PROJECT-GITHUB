from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    name: str

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: str
    onboarding_completed: bool = False
    created_at: datetime
    
    class Config:
        from_attributes = True

class UserUpdate(BaseModel):
    onboarding_completed: Optional[bool] = None

# Task Schemas
class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    priority: str = "medium"
    time_estimate: int = 30
    category: Optional[str] = None
    due_date: Optional[datetime] = None
    focus_mode: bool = False

class TaskCreate(TaskBase):
    pass

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None
    time_estimate: Optional[int] = None
    completed: Optional[bool] = None
    category: Optional[str] = None
    due_date: Optional[datetime] = None
    focus_mode: Optional[bool] = None

class TaskResponse(TaskBase):
    id: str
    user_id: str
    completed: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Habit Schemas
class HabitBase(BaseModel):
    name: str
    description: Optional[str] = None
    frequency: str = "daily"
    color: str = "#3b82f6"

class HabitCreate(HabitBase):
    pass

class HabitUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    frequency: Optional[str] = None
    color: Optional[str] = None

class HabitResponse(HabitBase):
    id: str
    user_id: str
    current_streak: int
    longest_streak: int
    completed_dates: List[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

# Goal Schemas
class MilestoneBase(BaseModel):
    title: str
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    order: int = 0

class MilestoneCreate(MilestoneBase):
    pass

class MilestoneResponse(MilestoneBase):
    id: str
    goal_id: str
    completed: bool
    completed_date: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class GoalBase(BaseModel):
    title: str
    description: Optional[str] = None
    category: str = "Personal"
    target_date: Optional[datetime] = None
    color: str = "#3b82f6"

class GoalCreate(GoalBase):
    milestones: Optional[List[MilestoneCreate]] = []

class GoalUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    target_date: Optional[datetime] = None
    progress: Optional[int] = None
    status: Optional[str] = None
    color: Optional[str] = None

class GoalResponse(GoalBase):
    id: str
    user_id: str
    progress: int
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    milestones: List[MilestoneResponse] = []
    
    class Config:
        from_attributes = True

# Focus Session Schemas
class FocusSessionBase(BaseModel):
    duration: int
    completed: bool = True

class FocusSessionCreate(FocusSessionBase):
    pass

class FocusSessionResponse(FocusSessionBase):
    id: str
    user_id: str
    date: datetime
    
    class Config:
        from_attributes = True

# Distraction Schemas
class DistractionBase(BaseModel):
    type: str
    source: str
    duration: int = 0
    focus_session_id: Optional[str] = None
    notes: Optional[str] = None

class DistractionCreate(DistractionBase):
    pass

class DistractionResponse(DistractionBase):
    id: str
    user_id: str
    date: datetime
    
    class Config:
        from_attributes = True

# Challenge Schemas
class ChallengeBase(BaseModel):
    title: str
    description: Optional[str] = None
    type: str = "weekly"
    start_date: datetime
    end_date: datetime
    target: int
    metric: str
    reward: Optional[str] = None

class ChallengeCreate(ChallengeBase):
    pass

class ChallengeResponse(ChallengeBase):
    id: str
    user_id: str
    current: int
    completed: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Time Block Schemas
class TimeBlockBase(BaseModel):
    title: str
    start_time: str
    end_time: str
    date: str
    task_id: Optional[str] = None
    color: str = "#3b82f6"
    notes: Optional[str] = None

class TimeBlockCreate(TimeBlockBase):
    pass

class TimeBlockUpdate(BaseModel):
    title: Optional[str] = None
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    date: Optional[str] = None
    task_id: Optional[str] = None
    color: Optional[str] = None
    notes: Optional[str] = None

class TimeBlockResponse(TimeBlockBase):
    id: str
    user_id: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Notification Schemas
class NotificationBase(BaseModel):
    type: str
    title: str
    message: str
    action_url: Optional[str] = None

class NotificationCreate(NotificationBase):
    pass

class NotificationResponse(NotificationBase):
    id: str
    user_id: str
    read: bool
    timestamp: datetime
    
    class Config:
        from_attributes = True

# Team Schemas
class TeamMemberBase(BaseModel):
    member_email: EmailStr
    member_name: str
    role: str = "partner"

class TeamMemberCreate(TeamMemberBase):
    pass

class TeamMemberResponse(TeamMemberBase):
    id: str
    user_id: str
    joined_at: datetime
    
    class Config:
        from_attributes = True

class SharedGoalCreate(BaseModel):
    goal_id: str
    shared_with_user_ids: List[str]

class SharedGoalResponse(BaseModel):
    id: str
    goal_id: str
    shared_with_user_id: str
    shared_at: datetime
    last_viewed: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Auth Schemas
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

# Activity Tracking Schemas
class UserActivityBase(BaseModel):
    url: str
    domain: str
    title: Optional[str] = None
    start_time: datetime
    end_time: datetime
    duration_seconds: int

class UserActivityCreate(UserActivityBase):
    pass

class UserActivityResponse(UserActivityBase):
    id: str
    user_id: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class ActivityBatchCreate(BaseModel):
    activities: List[UserActivityCreate]

# YouTube Watch History Schemas
class YouTubeWatchHistoryBase(BaseModel):
    video_title: str
    video_id: Optional[str] = None
    watch_duration: int = 0  # seconds
    url: Optional[str] = None

class YouTubeWatchHistoryCreate(YouTubeWatchHistoryBase):
    pass

class YouTubeWatchHistoryResponse(YouTubeWatchHistoryBase):
    id: str
    user_id: str
    watched_at: datetime
    
    class Config:
        from_attributes = True

# Mood Entry Schemas
class MoodEntryBase(BaseModel):
    mood: str  # excellent, good, neutral, sad, very-sad
    notes: Optional[str] = None

class MoodEntryCreate(MoodEntryBase):
    pass

class MoodEntryResponse(MoodEntryBase):
    id: str
    user_id: str
    date: datetime
    created_at: datetime
    
    class Config:
        from_attributes = True

# Deadline Reminder Schemas
class DeadlineReminderBase(BaseModel):
    task_id: str
    reminder_type: str  # 2_days_before, 1_day_before, day_of
    due_date: datetime

class DeadlineReminderCreate(DeadlineReminderBase):
    pass

class DeadlineReminderResponse(DeadlineReminderBase):
    id: str
    user_id: str
    sent: bool
    sent_at: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

