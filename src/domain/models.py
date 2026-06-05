from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Any
from src.domain.interfaces import IObserver

@dataclass
class User:
    id: int
    name: str
    email: str
    phone: str
    # Preferences e.g. {"channels": ["email", "push"], "categories": ["Exam", "General"]}
    preferences: Dict[str, List[str]] = field(default_factory=lambda: {
        "channels": ["email", "push"],
        "categories": ["Exam", "Event", "General"]
    })

@dataclass
class Announcement:
    id: int
    title: str
    content: str
    category: str  # e.g., "Exam", "Event", "General"
    created_at: datetime = field(default_factory=datetime.now)
    author: str = "Academician"

@dataclass
class Notification:
    id: int
    user_id: int
    announcement_id: int
    channel: str  # "email", "sms", "push"
    status: str   # "pending", "sent", "failed"
    sent_at: datetime = field(default_factory=datetime.now)
    error_message: str = ""

@dataclass
class Student(User, IObserver):
    student_no: str = ""

    async def update(self, announcement: Announcement) -> None:
        # Check if announcement category matches student preferences
        if announcement.category in self.preferences.get("categories", []):
            from src.infrastructure.notification_factory import NotificationFactory
            # Send notification via each preferred channel
            for channel in self.preferences.get("channels", []):
                try:
                    sender = NotificationFactory.create_notification(channel)
                    await sender.send(self, announcement)
                except Exception as e:
                    from src.infrastructure.logger import Logger
                    Logger().error(f"Error sending notification to Student {self.name} via {channel}: {e}")

@dataclass
class Teacher(User, IObserver):
    department: str = ""

    async def update(self, announcement: Announcement) -> None:
        # Check if announcement category matches teacher preferences
        if announcement.category in self.preferences.get("categories", []):
            from src.infrastructure.notification_factory import NotificationFactory
            # Send notification via each preferred channel
            for channel in self.preferences.get("channels", []):
                try:
                    sender = NotificationFactory.create_notification(channel)
                    await sender.send(self, announcement)
                except Exception as e:
                    from src.infrastructure.logger import Logger
                    Logger().error(f"Error sending notification to Teacher {self.name} via {channel}: {e}")

