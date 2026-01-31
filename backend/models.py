from datetime import datetime
from typing import Optional

class Task:
    def __init__(self, id=None, title="", description="", priority="medium", 
                 status="pending", category="other", estimated_duration=None,
                 deadline=None, created_at=None, completed_at=None):
        self.id = id or str(datetime.now().timestamp())
        self.title = title
        self.description = description
        self.priority = priority  # high, medium, low
        self.status = status  # pending, in_progress, completed, cancelled
        self.category = category  # work, personal, health, other
        self.estimated_duration = estimated_duration  # minutes (can be None)
        self.deadline = deadline
        self.created_at = created_at or datetime.now().isoformat()
        self.completed_at = completed_at
    
    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority,
            "status": self.status,
            "category": self.category,
            "estimated_duration": self.estimated_duration,
            "deadline": self.deadline,
            "created_at": self.created_at,
            "completed_at": self.completed_at
        }
    
    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data.get("id"),
            title=data.get("title", ""),
            description=data.get("description", ""),
            priority=data.get("priority", "medium"),
            status=data.get("status", "pending"),
            category=data.get("category", "other"),
            estimated_duration=data.get("estimated_duration", 30),
            deadline=data.get("deadline"),
            created_at=data.get("created_at"),
            completed_at=data.get("completed_at")
        )

# In-memory storage (replace with database later)
users_store = []  # {id, username, email, password_hash, created_at}
tasks_store = {}  # {user_id: [tasks]}
mood_history = {}  # {user_id: [mood_entries]}


