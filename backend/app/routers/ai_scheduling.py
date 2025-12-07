from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from datetime import datetime, date
from pydantic import BaseModel
from app.database import get_db
from app import models, auth
from app.services.llm_service import get_llm_service
from app.services.activity_analyzer import ActivityAnalyzer

router = APIRouter()

class ScheduleItemRequest(BaseModel):
    time: str  # HH:mm format
    duration: int  # minutes
    task: str
    priority: str  # high, medium, low

class GenerateScheduleRequest(BaseModel):
    date: Optional[str] = None  # YYYY-MM-DD, defaults to today

class ScheduleItemResponse(BaseModel):
    time: str
    duration: int
    task: str
    priority: str
    explanation: Optional[str] = None

class GenerateScheduleResponse(BaseModel):
    schedule: List[ScheduleItemResponse]
    insights: Dict[str, Any]
    mood_context: Optional[str] = None

@router.post("/generate-schedule", response_model=GenerateScheduleResponse)
async def generate_schedule(
    request: GenerateScheduleRequest,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    """Generate an AI-powered day planner schedule"""
    try:
        # Get target date
        target_date = datetime.strptime(request.date, "%Y-%m-%d").date() if request.date else date.today()
        
        # Get user's tasks (incomplete, with due dates)
        tasks = db.query(models.Task).filter(
            models.Task.user_id == current_user.id,
            models.Task.completed == False
        ).all()
        
        # Get time blocks for the day
        time_blocks = db.query(models.TimeBlock).filter(
            models.TimeBlock.user_id == current_user.id,
            models.TimeBlock.date == target_date.isoformat()
        ).all()
        
        # Get mood patterns
        mood_patterns = db.query(models.MoodEntry).filter(
            models.MoodEntry.user_id == current_user.id
        ).order_by(models.MoodEntry.date.desc()).limit(30).all()
        
        # Get today's mood if exists
        today_mood = db.query(models.MoodEntry).filter(
            models.MoodEntry.user_id == current_user.id,
            db.func.date(models.MoodEntry.date) == target_date
        ).first()
        
        # Analyze activity patterns
        analyzer = ActivityAnalyzer(db, current_user.id)
        activity_summary = analyzer.get_summary_for_llm(days=30)
        patterns = analyzer.analyze_patterns(days=30)
        
        # Get blocked apps (from user settings - we'll need to add this to the user model or get from a settings endpoint)
        # For now, we'll use a default list
        blocked_apps = ["Instagram", "Facebook", "Twitter", "TikTok", "YouTube", "Reddit"]
        
        # Build prompt for LLM
        system_prompt = """You are an AI productivity coach that creates optimized daily schedules. 
Your goal is to help users maximize their productivity by:
1. Scheduling high-priority tasks during peak focus hours
2. Considering user's mood and energy levels
3. Incorporating breaks at optimal intervals
4. Avoiding scheduling breaks during study/focus blocks
5. Respecting existing time blocks
6. Suggesting realistic time allocations based on task estimates

Return a JSON array of schedule items with this format:
[
  {
    "time": "09:00",
    "duration": 90,
    "task": "Task name",
    "priority": "high|medium|low",
    "explanation": "Why this task is scheduled here"
  }
]

Schedule items should:
- Start no earlier than 8:00 AM
- End no later than 10:00 PM
- Have reasonable durations (15-180 minutes)
- Include breaks between focus sessions
- Prioritize tasks with approaching deadlines
"""
        
        # Build user prompt
        tasks_description = "\n".join([
            f"- {t.title} (Priority: {t.priority}, Estimated: {t.time_estimate} min, Due: {t.due_date.strftime('%Y-%m-%d') if t.due_date else 'No deadline'})"
            for t in tasks[:20]  # Limit to top 20 tasks
        ])
        
        existing_blocks_description = "\n".join([
            f"- {tb.title}: {tb.start_time} - {tb.end_time}"
            for tb in time_blocks
        ]) if time_blocks else "None"
        
        mood_context = ""
        if today_mood:
            mood_context = f"\nToday's Mood: {today_mood.mood}"
            if today_mood.notes:
                mood_context += f" ({today_mood.notes})"
        
        mood_trend = ""
        if len(mood_patterns) >= 7:
            recent_moods = [m.mood for m in mood_patterns[:7]]
            mood_scores = {
                "excellent": 5, "good": 4, "neutral": 3, "sad": 2, "very-sad": 1
            }
            avg_score = sum(mood_scores.get(m, 3) for m in recent_moods) / len(recent_moods)
            if avg_score >= 4:
                mood_trend = "User has been in good mood recently - can handle more challenging tasks."
            elif avg_score <= 2:
                mood_trend = "User has been in lower mood recently - suggest lighter tasks and more breaks."
        
        user_prompt = f"""Generate an optimized schedule for {target_date.strftime('%B %d, %Y')}.

TASKS TO SCHEDULE:
{tasks_description if tasks else 'No pending tasks'}

EXISTING TIME BLOCKS (must be respected):
{existing_blocks_description}

ACTIVITY PATTERNS:
{activity_summary}

MOOD INFORMATION:
{mood_context}
{mood_trend}

BLOCKED APPS (avoid scheduling breaks during study time when these are blocked):
{', '.join(blocked_apps)}

GUIDELINES:
- Schedule high-priority tasks during peak productivity hours: {', '.join(f'{h}:00' for h in patterns['peak_hours'][:3])}
- Avoid scheduling important tasks during low energy hours: {', '.join(f'{h}:00' for h in patterns['low_energy_hours'][:3]) if patterns['low_energy_hours'] else 'None'}
- Include breaks every {int(patterns['typical_break_duration'])} minutes approximately
- Each break should be 5-15 minutes
- Consider task time estimates when scheduling
- Tasks with deadlines approaching should be prioritized
- Schedule similar tasks together to minimize context switching

Return ONLY valid JSON array, no markdown formatting or additional text."""

        # Get LLM service and generate schedule
        llm_service = get_llm_service()
        llm_response = await llm_service.generate(
            prompt=user_prompt,
            system_prompt=system_prompt,
            max_tokens=2000
        )
        
        # Parse LLM response (expecting JSON)
        import json
        import re
        
        # Extract JSON from response (in case LLM adds markdown or extra text)
        json_match = re.search(r'\[.*\]', llm_response, re.DOTALL)
        if json_match:
            schedule_json = json_match.group(0)
        else:
            schedule_json = llm_response
        
        try:
            schedule_items = json.loads(schedule_json)
        except json.JSONDecodeError:
            # Fallback: create a simple schedule from tasks
            schedule_items = []
            current_time = 9 * 60  # 9:00 AM in minutes
            
            for task in sorted(tasks, key=lambda t: (
                t.due_date is not None,  # Tasks with due dates first
                {"high": 0, "medium": 1, "low": 2}.get(t.priority, 1)
            ))[:6]:  # Top 6 tasks
                duration = min(task.time_estimate or 60, 120)
                hours = current_time // 60
                minutes = current_time % 60
                time_str = f"{hours:02d}:{minutes:02d}"
                
                schedule_items.append({
                    "time": time_str,
                    "duration": duration,
                    "task": task.title,
                    "priority": task.priority,
                    "explanation": f"Scheduled based on priority and time estimate"
                })
                
                current_time += duration + 15  # Add 15 min break
        
        # Format schedule items
        formatted_schedule = []
        for item in schedule_items[:10]:  # Limit to 10 items
            formatted_schedule.append(ScheduleItemResponse(
                time=item.get("time", "09:00"),
                duration=item.get("duration", 60),
                task=item.get("task", "Task"),
                priority=item.get("priority", "medium"),
                explanation=item.get("explanation")
            ))
        
        # Generate insights
        insights = {
            "total_tasks": len(tasks),
            "scheduled_tasks": len(formatted_schedule),
            "peak_hours_utilized": any(
                int(item.time.split(":")[0]) in patterns['peak_hours'][:3]
                for item in formatted_schedule
            ),
            "estimated_total_duration": sum(item.duration for item in formatted_schedule),
            "mood_considered": today_mood is not None
        }
        
        return GenerateScheduleResponse(
            schedule=formatted_schedule,
            insights=insights,
            mood_context=mood_context.strip() if mood_context else None
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating schedule: {str(e)}")

