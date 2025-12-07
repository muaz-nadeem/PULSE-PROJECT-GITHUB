from sqlalchemy.orm import Session
from datetime import datetime, timedelta, date
from typing import List
from app import models

class DeadlineReminderService:
    def __init__(self, db: Session):
        self.db = db
    
    def check_and_create_reminders(self):
        """Check tasks with deadlines and create reminders"""
        today = date.today()
        
        # Get all incomplete tasks with due dates
        tasks_with_deadlines = self.db.query(models.Task).filter(
            models.Task.completed == False,
            models.Task.due_date.isnot(None)
        ).all()
        
        reminders_created = 0
        
        for task in tasks_with_deadlines:
            if not task.due_date:
                continue
            
            due_date = task.due_date.date() if isinstance(task.due_date, datetime) else task.due_date
            days_until_due = (due_date - today).days
            
            # Create reminders based on days until deadline
            reminder_types_to_create = []
            
            if days_until_due == 2:
                reminder_types_to_create.append("2_days_before")
            elif days_until_due == 1:
                reminder_types_to_create.append("1_day_before")
            elif days_until_due == 0:
                reminder_types_to_create.append("day_of")
            elif days_until_due < 0:
                # Overdue - remind every day
                reminder_types_to_create.append("overdue")
            
            for reminder_type in reminder_types_to_create:
                # Check if reminder already exists and not sent, or if we need to create new one
                existing = self.db.query(models.DeadlineReminder).filter(
                    models.DeadlineReminder.user_id == task.user_id,
                    models.DeadlineReminder.task_id == task.id,
                    models.DeadlineReminder.reminder_type == reminder_type,
                    models.DeadlineReminder.sent == False
                ).first()
                
                if not existing:
                    # Create new reminder
                    reminder = models.DeadlineReminder(
                        user_id=task.user_id,
                        task_id=task.id,
                        reminder_type=reminder_type,
                        due_date=task.due_date,
                        sent=False
                    )
                    self.db.add(reminder)
                    reminders_created += 1
        
        self.db.commit()
        return reminders_created
    
    def send_pending_reminders(self):
        """Send notifications for pending reminders"""
        pending_reminders = self.db.query(models.DeadlineReminder).filter(
            models.DeadlineReminder.sent == False,
            models.DeadlineReminder.due_date >= datetime.now() - timedelta(days=1)  # Include overdue
        ).all()
        
        notifications_created = 0
        
        for reminder in pending_reminders:
            task = self.db.query(models.Task).filter(
                models.Task.id == reminder.task_id
            ).first()
            
            if not task or task.completed:
                # Task completed, mark reminder as sent and skip
                reminder.sent = True
                reminder.sent_at = datetime.now()
                continue
            
            # Determine reminder message based on type
            due_date = reminder.due_date.date() if isinstance(reminder.due_date, datetime) else reminder.due_date
            today = date.today()
            days_until_due = (due_date - today).days
            
            if reminder.reminder_type == "2_days_before":
                title = "Deadline Approaching"
                message = f'Task "{task.title}" is due in 2 days ({due_date.strftime("%B %d, %Y")}).'
            elif reminder.reminder_type == "1_day_before":
                title = "Deadline Tomorrow"
                message = f'Task "{task.title}" is due tomorrow ({due_date.strftime("%B %d, %Y")}).'
            elif reminder.reminder_type == "day_of":
                title = "Deadline Today"
                message = f'Task "{task.title}" is due today!'
            elif reminder.reminder_type == "overdue" or days_until_due < 0:
                title = "Task Overdue"
                message = f'Task "{task.title}" was due on {due_date.strftime("%B %d, %Y")} and is now overdue.'
            else:
                continue
            
            # Create notification
            notification = models.Notification(
                user_id=reminder.user_id,
                type="reminder",
                title=title,
                message=message,
                action_url=f"/tasks?task={task.id}",
                read=False
            )
            self.db.add(notification)
            
            # Mark reminder as sent
            reminder.sent = True
            reminder.sent_at = datetime.now()
            notifications_created += 1
        
        self.db.commit()
        return notifications_created
    
    def process_deadline_reminders(self):
        """Main method to process all deadline reminders"""
        reminders_created = self.check_and_create_reminders()
        notifications_sent = self.send_pending_reminders()
        
        return {
            "reminders_created": reminders_created,
            "notifications_sent": notifications_sent
        }

