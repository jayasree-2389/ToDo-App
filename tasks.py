"""
Task Model for Todo List Application
Represents a task with all its attributes and methods
Updated to work with MVC+DAO architecture and MySQL database
"""

from datetime import datetime
from typing import Optional

class Task:
    """
    Task data model with validation and database support
    
    Attributes:
        id (int): Database ID (auto-generated)
        title (str): Task title (required)
        description (str): Task description (optional)
        due_date (datetime): When task is due (optional)
        priority (str): Task priority (low, medium, high, critical)
        category (str): Task category for organization
        status (str): Task status (pending, completed, cancelled)
    """
    
    def __init__(self, 
                 title: str, 
                 description: str = "", 
                 due_date: Optional[datetime] = None,
                 priority: str = "medium",
                 category: str = "General",
                 status: str = "pending",
                 task_id: Optional[int] = None):
        """
        Initialize a new task
        
        Args:
            title (str): Task title (required)
            description (str): Task description (optional)
            due_date (datetime, optional): When task is due
            priority (str): Task priority level
            category (str): Task category
            status (str): Task completion status
            task_id (int, optional): Database ID
        """
        self.id = task_id  # Database ID
        self.title = self._validate_title(title)
        self.description = description if description else ""
        self.due_date = due_date
        self.priority = self._validate_priority(priority)
        self.category = category if category else "General"
        self.status = self._validate_status(status)
    
    def _validate_title(self, title: str) -> str:
        """Validate task title"""
        if not title or not title.strip():
            raise ValueError("Task title cannot be empty")
        if len(title) > 255:
            raise ValueError("Task title cannot exceed 255 characters")
        return title.strip()
    
    def _validate_priority(self, priority: str) -> str:
        """Validate task priority"""
        valid_priorities = ['low', 'medium', 'high', 'critical']
        priority_lower = priority.lower()
        if priority_lower not in valid_priorities:
            return 'medium'  # Default to medium if invalid
        return priority_lower
    
    def _validate_status(self, status: str) -> str:
        """Validate task status"""
        valid_statuses = ['pending', 'completed', 'cancelled']
        status_lower = status.lower()
        if status_lower not in valid_statuses:
            return 'pending'  # Default to pending if invalid
        return status_lower
    
    def mark_completed(self):
        """Mark task as completed"""
        self.status = "completed"
    
    def mark_pending(self):
        """Mark task as pending"""
        self.status = "pending"
    
    def mark_cancelled(self):
        """Mark task as cancelled"""
        self.status = "cancelled"
    
    def is_completed(self) -> bool:
        """Check if task is completed"""
        return self.status == "completed"
    
    def is_overdue(self) -> bool:
        """Check if task is overdue"""
        if not self.due_date:
            return False
        return datetime.now() > self.due_date and not self.is_completed()
    
    def get_priority_emoji(self) -> str:
        """Get emoji representation of priority"""
        priority_emojis = {
            'low': '🟢',
            'medium': '🟡', 
            'high': '🟠',
            'critical': '🔴'
        }
        return priority_emojis.get(self.priority, '🟡')
    
    def get_status_emoji(self) -> str:
        """Get emoji representation of status"""
        status_emojis = {
            'pending': '⏳',
            'completed': '✅',
            'cancelled': '❌'
        }
        return status_emojis.get(self.status, '⏳')
    
    def format_due_date(self) -> str:
        """Format due date for display"""
        if not self.due_date:
            return "No due date"
        return self.due_date.strftime("%Y-%m-%d %H:%M")
    
    def to_dict(self) -> dict:
        """Convert task to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'priority': self.priority,
            'category': self.category,
            'status': self.status
        }
    
    def __str__(self) -> str:
        """String representation of task"""
        status_emoji = self.get_status_emoji()
        priority_emoji = self.get_priority_emoji()
        due_str = self.format_due_date()
        
        return f"{status_emoji} {self.title} | {priority_emoji} {self.priority.title()} | 📅 {due_str} | 🏷️ {self.category}"
    
    def __repr__(self) -> str:
        """Developer representation of task"""
        return f"Task(id={self.id}, title='{self.title}', status='{self.status}', priority='{self.priority}')"
    
    def detailed_str(self) -> str:
        """Detailed string representation for full task display"""
        lines = []
        lines.append(f"📝 Task: {self.title}")
        
        if self.description:
            lines.append(f"📄 Description: {self.description}")
        
        lines.append(f"📊 Status: {self.get_status_emoji()} {self.status.title()}")
        lines.append(f"⚡ Priority: {self.get_priority_emoji()} {self.priority.title()}")
        lines.append(f"🏷️ Category: {self.category}")
        lines.append(f"📅 Due Date: {self.format_due_date()}")
        
        if self.id:
            lines.append(f"🆔 ID: {self.id}")
        
        if self.is_overdue():
            lines.append("⚠️ STATUS: OVERDUE!")
        
        return "\n".join(lines)


# Legacy compatibility - keep the lowercase class for existing code
class task(Task):
    """
    Legacy task class for backward compatibility
    Maintains the original interface while extending the new Task class
    """
    
    def __init__(self, 
                 title, 
                 description="", 
                 status="Not Completed", 
                 due_date=None,
                 category="General",
                 task_id=None):
        # Map old status values to new ones
        new_status = "pending"
        if status == "Completed":
            new_status = "completed"
        elif status == "Cancelled":
            new_status = "cancelled"
        
        # Call parent constructor with mapped values
        super().__init__(
            title=title,
            description=description,
            due_date=due_date,
            priority="medium",  # Default priority for legacy tasks
            category=category,
            status=new_status,
            task_id=task_id
        )
        
        # Legacy properties for compatibility
        self.descrp = self.description  # Legacy property name
        self.tsk_completed = self.is_completed()  # Legacy property
    
    def mark_task_completed(self):
        """Legacy method - mark task as completed"""
        self.mark_completed()
        self.tsk_completed = True
        self.status = "Completed"  # Keep legacy status for compatibility
