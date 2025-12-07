from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Dict, List, Any
from app import models
from collections import defaultdict

class ActivityAnalyzer:
    def __init__(self, db: Session, user_id: str):
        self.db = db
        self.user_id = user_id
    
    def analyze_patterns(self, days: int = 30) -> Dict[str, Any]:
        """Analyze user activity patterns for LLM context"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Get activities
        activities = self.db.query(models.UserActivity).filter(
            models.UserActivity.user_id == self.user_id,
            models.UserActivity.start_time >= start_date
        ).all()
        
        # Get focus sessions
        focus_sessions = self.db.query(models.FocusSession).filter(
            models.FocusSession.user_id == self.user_id,
            models.FocusSession.date >= start_date
        ).all()
        
        # Get distractions
        distractions = self.db.query(models.Distraction).filter(
            models.Distraction.user_id == self.user_id,
            models.Distraction.date >= start_date
        ).all()
        
        # Analyze peak productivity hours
        hourly_productivity = self._analyze_hourly_patterns(activities, focus_sessions)
        
        # Analyze most distracting times
        distracting_hours = self._analyze_distracting_times(distractions)
        
        # Analyze typical break patterns
        break_patterns = self._analyze_break_patterns(activities, focus_sessions)
        
        # Analyze focus session effectiveness
        focus_effectiveness = self._analyze_focus_effectiveness(focus_sessions, distractions)
        
        # Top productive domains
        productive_domains = self._analyze_productive_domains(activities)
        
        return {
            "peak_hours": hourly_productivity["peak_hours"],
            "low_energy_hours": hourly_productivity["low_energy_hours"],
            "average_focus_duration": focus_effectiveness["average_duration"],
            "most_productive_domains": productive_domains,
            "distracting_hours": distracting_hours,
            "typical_break_duration": break_patterns["average_duration"],
            "break_frequency": break_patterns["frequency"],
            "focus_session_success_rate": focus_effectiveness["success_rate"],
            "total_active_hours_per_day": hourly_productivity["total_hours_per_day"]
        }
    
    def _analyze_hourly_patterns(self, activities: List, focus_sessions: List) -> Dict[str, Any]:
        """Analyze when user is most productive during the day"""
        hourly_activity = defaultdict(float)  # hour -> total minutes
        hourly_focus = defaultdict(int)  # hour -> count of focus sessions
        
        for activity in activities:
            hour = activity.start_time.hour
            minutes = activity.duration_seconds / 60
            hourly_activity[hour] += minutes
        
        for session in focus_sessions:
            hour = session.date.hour
            hourly_focus[hour] += 1
        
        # Calculate productivity score (weight: focus sessions count more)
        hourly_scores = {}
        for hour in range(24):
            activity_minutes = hourly_activity.get(hour, 0)
            focus_count = hourly_focus.get(hour, 0)
            # Weight: focus sessions * 10, activity minutes * 1
            hourly_scores[hour] = (focus_count * 10) + (activity_minutes * 0.1)
        
        # Find peak hours (top 3)
        sorted_hours = sorted(hourly_scores.items(), key=lambda x: x[1], reverse=True)
        peak_hours = [hour for hour, score in sorted_hours[:3] if score > 0]
        
        # Find low energy hours (bottom 3 with some activity)
        low_energy_hours = [hour for hour, score in sorted_hours[-3:] if score < 5]
        
        # Calculate average active hours per day
        total_minutes = sum(hourly_activity.values())
        days = max(1, (datetime.now() - (datetime.now() - timedelta(days=30))).days)
        total_hours_per_day = (total_minutes / 60) / days
        
        return {
            "peak_hours": peak_hours,
            "low_energy_hours": low_energy_hours,
            "total_hours_per_day": round(total_hours_per_day, 1),
            "hourly_scores": hourly_scores
        }
    
    def _analyze_distracting_times(self, distractions: List) -> List[int]:
        """Find hours when user is most distracted"""
        hourly_distractions = defaultdict(int)
        
        for distraction in distractions:
            hour = distraction.date.hour
            hourly_distractions[hour] += 1
        
        # Find top 3 most distracting hours
        sorted_hours = sorted(hourly_distractions.items(), key=lambda x: x[1], reverse=True)
        return [hour for hour, count in sorted_hours[:3]]
    
    def _analyze_break_patterns(self, activities: List, focus_sessions: List) -> Dict[str, Any]:
        """Analyze typical break durations and frequency"""
        # This is a simplified analysis
        # In a real implementation, you'd analyze gaps between focus sessions
        
        # Calculate average gap between activities (simple break estimate)
        if len(activities) < 2:
            return {
                "average_duration": 5,  # Default 5 minutes
                "frequency": "every_90_minutes"
            }
        
        # Group activities by day and analyze gaps
        gaps = []
        activities_by_date = defaultdict(list)
        for activity in activities:
            date_key = activity.start_time.date()
            activities_by_date[date_key].append(activity)
        
        for date_activities in activities_by_date.values():
            sorted_activities = sorted(date_activities, key=lambda x: x.start_time)
            for i in range(len(sorted_activities) - 1):
                gap = (sorted_activities[i + 1].start_time - sorted_activities[i].end_time).total_seconds() / 60
                if 1 < gap < 120:  # Breaks between 1 min and 2 hours
                    gaps.append(gap)
        
        avg_duration = sum(gaps) / len(gaps) if gaps else 5
        
        # Estimate frequency (every X minutes of activity)
        total_activity_minutes = sum(a.duration_seconds / 60 for a in activities)
        break_count = len(gaps)
        frequency_minutes = total_activity_minutes / break_count if break_count > 0 else 90
        
        return {
            "average_duration": round(avg_duration, 1),
            "frequency": f"every_{int(frequency_minutes)}_minutes" if frequency_minutes < 120 else "infrequent"
        }
    
    def _analyze_focus_effectiveness(self, focus_sessions: List, distractions: List) -> Dict[str, Any]:
        """Analyze focus session effectiveness"""
        if not focus_sessions:
            return {
                "average_duration": 25,
                "success_rate": 0.8
            }
        
        # Calculate average duration
        avg_duration = sum(s.duration for s in focus_sessions) / len(focus_sessions)
        
        # Calculate success rate (sessions without distractions nearby)
        successful_sessions = 0
        for session in focus_sessions:
            session_start = session.date
            session_end = session_start + timedelta(minutes=session.duration)
            
            # Check if there were distractions during the session
            session_distractions = [
                d for d in distractions
                if session_start <= d.date <= session_end
            ]
            
            if len(session_distractions) == 0:
                successful_sessions += 1
        
        success_rate = successful_sessions / len(focus_sessions) if focus_sessions else 0
        
        return {
            "average_duration": round(avg_duration, 1),
            "success_rate": round(success_rate, 2),
            "total_sessions": len(focus_sessions),
            "successful_sessions": successful_sessions
        }
    
    def _analyze_productive_domains(self, activities: List) -> List[Dict[str, Any]]:
        """Find domains where user spends most productive time"""
        domain_times = defaultdict(float)
        
        # Filter out likely unproductive domains
        unproductive_keywords = [
            "social", "entertainment", "shopping", "news", "gaming",
            "facebook", "instagram", "twitter", "tiktok", "youtube", "reddit"
        ]
        
        for activity in activities:
            domain = activity.domain.lower()
            # Skip if domain seems unproductive
            if any(keyword in domain for keyword in unproductive_keywords):
                continue
            
            minutes = activity.duration_seconds / 60
            domain_times[domain] += minutes
        
        # Get top 5 productive domains
        sorted_domains = sorted(domain_times.items(), key=lambda x: x[1], reverse=True)
        return [
            {"domain": domain, "minutes": round(minutes, 1)}
            for domain, minutes in sorted_domains[:5]
        ]
    
    def get_summary_for_llm(self, days: int = 30) -> str:
        """Get a formatted summary for LLM prompts"""
        patterns = self.analyze_patterns(days)
        
        summary = f"""User Activity Patterns (last {days} days):
        
Peak Productivity Hours: {', '.join(f'{h}:00' for h in patterns['peak_hours'])} (UTC)
Low Energy Hours: {', '.join(f'{h}:00' for h in patterns['low_energy_hours'])} (UTC)
Average Daily Active Hours: {patterns['total_active_hours_per_day']} hours
Average Focus Session Duration: {patterns['average_focus_duration']} minutes
Focus Session Success Rate: {int(patterns['focus_session_success_rate'] * 100)}%
Typical Break Duration: {patterns['typical_break_duration']} minutes
Most Distracting Hours: {', '.join(f'{h}:00' for h in patterns['distracting_hours'])} (UTC)

Most Productive Domains:
"""
        for domain_info in patterns['most_productive_domains']:
            summary += f"- {domain_info['domain']}: {domain_info['minutes']} minutes\n"
        
        return summary

