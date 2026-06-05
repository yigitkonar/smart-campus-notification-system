import threading
import json
from typing import Dict, List, ClassVar, Any
from src.infrastructure.logger import Logger

class NotificationWebSocketManager:
    """
    Singleton WebSocket manager to manage active campus user connections
    and broadcast real-time notifications.
    """
    _instance: ClassVar['NotificationWebSocketManager'] = None
    _lock = threading.Lock()

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super(NotificationWebSocketManager, cls).__new__(cls)
                    cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        # Maps user_id (int) -> list of active WebSocket objects
        self.active_connections: Dict[int, List[Any]] = {}
        self.logger = Logger()

    def connect(self, user_id: int, websocket: Any):
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
        self.active_connections[user_id].append(websocket)
        self.logger.info(f"[WebSocket] User {user_id} connected. Active connections for user: {len(self.active_connections[user_id])}")

    def disconnect(self, user_id: int, websocket: Any):
        if user_id in self.active_connections:
            if websocket in self.active_connections[user_id]:
                self.active_connections[user_id].remove(websocket)
                self.logger.info(f"[WebSocket] User {user_id} disconnected.")
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]

    async def send_personal_message(self, message: dict, user_id: int) -> bool:
        """
        Sends an announcement or toast message to a specific user.
        """
        connections = self.active_connections.get(user_id, [])
        if not connections:
            self.logger.warning(f"[WebSocket] User {user_id} is offline. Message not delivered via WebSocket.")
            return False
        
        delivered = False
        for connection in list(connections):
            try:
                # Assuming connection has send_json method (standard in FastAPI WebSocket)
                await connection.send_json(message)
                delivered = True
            except Exception as e:
                self.logger.error(f"[WebSocket] Failed to send message to user {user_id}: {e}")
                # Clean up broken connection
                self.disconnect(user_id, connection)
        return delivered

    async def broadcast(self, message: dict):
        """
        Broadcasts message to all connected clients.
        """
        self.logger.info(f"[WebSocket] Broadcasting message to all connected users.")
        for user_id in list(self.active_connections.keys()):
            await self.send_personal_message(message, user_id)
