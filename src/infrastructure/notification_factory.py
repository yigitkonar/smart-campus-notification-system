from abc import ABC, abstractmethod
from src.domain.models import User, Announcement
from src.infrastructure.logger import Logger
from src.infrastructure.websocket_manager import NotificationWebSocketManager

class INotification(ABC):
    """
    Abstract interface for all notification types.
    """
    @abstractmethod
    async def send(self, user: User, announcement: Announcement) -> bool:
        """
        Sends the announcement details to a specific user.
        Returns True if successful, False otherwise.
        """
        pass

class EmailNotification(INotification):
    def __init__(self):
        self.logger = Logger()
        self.ws_manager = NotificationWebSocketManager()

    async def send(self, user: User, announcement: Announcement) -> bool:
        self.logger.info(
            f"[EMAIL SENDER] Sending Email to {user.name} ({user.email}). "
            f"Subject: {announcement.category} - {announcement.title}. "
            f"Content: {announcement.content[:50]}..."
        )
        # Broadcast simulation log to connected clients for live demonstration
        await self.ws_manager.broadcast({
            "type": "simulation_log",
            "message": f"✉️ [E-POSTA] Gönderilen: {user.name} ({user.email}) | Konu: {announcement.title}"
        })
        return True

class SMSNotification(INotification):
    def __init__(self):
        self.logger = Logger()
        self.ws_manager = NotificationWebSocketManager()

    async def send(self, user: User, announcement: Announcement) -> bool:
        self.logger.info(
            f"[SMS SENDER] Sending SMS to {user.name} ({user.phone}). "
            f"Text: Smart Campus notification: {announcement.title}"
        )
        # Broadcast simulation log to connected clients for live demonstration
        await self.ws_manager.broadcast({
            "type": "simulation_log",
            "message": f"📱 [SMS] Gönderilen: {user.name} ({user.phone}) | İçerik: {announcement.title}"
        })
        return True

class PushNotification(INotification):
    def __init__(self):
        self.logger = Logger()
        self.ws_manager = NotificationWebSocketManager()

    async def send(self, user: User, announcement: Announcement) -> bool:
        self.logger.info(
            f"[PUSH SENDER] Sending real-time push notification to {user.name} via WebSocket manager."
        )
        message_data = {
            "type": "notification",
            "user_id": user.id,
            "announcement_id": announcement.id,
            "title": announcement.title,
            "category": announcement.category,
            "content": announcement.content,
            "created_at": announcement.created_at.isoformat()
        }
        # Attempt to deliver via active WebSocket connections
        delivered = await self.ws_manager.send_personal_message(message_data, user.id)
        
        # Broadcast simulation log
        status_str = "BAŞARILI (Çevrimiçi)" if delivered else "ÇEVRİMDIŞI (İletilmedi)"
        await self.ws_manager.broadcast({
            "type": "simulation_log",
            "message": f"🔔 [ANLIK BİLDİRİM] Alıcı: {user.name} | Durum: {status_str} | Konu: {announcement.title}"
        })
        return delivered

class NotificationFactory:
    """
    Factory class to instantiate correct notification sender based on channel type.
    """
    @staticmethod
    def create_notification(channel_type: str) -> INotification:
        channel_type = channel_type.lower().strip()
        if channel_type == "email":
            return EmailNotification()
        elif channel_type == "sms":
            return SMSNotification()
        elif channel_type in ("push", "websocket"):
            return PushNotification()
        else:
            logger = Logger()
            logger.error(f"NotificationFactory: Invalid channel type '{channel_type}' requested.")
            raise ValueError(f"Unsupported notification channel: {channel_type}")
