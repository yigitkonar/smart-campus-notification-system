import sys
import os
import asyncio

# Add src to python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.domain.models import Announcement
from src.application.observer import AnnouncementPublisher, get_seed_users
from src.infrastructure.websocket_manager import NotificationWebSocketManager

class MockWebSocket:
    def __init__(self, client_name: str):
        self.client_name = client_name
        self.sent_messages = []

    async def send_json(self, message: dict):
        self.sent_messages.append(message)
        print(f"[Mock WebSocket Client: {self.client_name}] RECEIVED TOAST: {message['title']} - {message['content']}")

async def run_observer_verification():
    print("=== STARTING OBSERVER PATTERN VERIFICATION ===")
    
    # 1. Initialize Publisher and WebSocket Manager
    publisher = AnnouncementPublisher()
    ws_manager = NotificationWebSocketManager()
    
    # 2. Get Seed Users and register them as observers
    seed_users = get_seed_users()
    for user in seed_users:
        publisher.attach(user)
        
    print("\n--- Connecting Yiğit (User ID: 2) to WebSockets (Online) ---")
    mock_ws_yigit = MockWebSocket("Yiğit's Browser")
    ws_manager.connect(user_id=2, websocket=mock_ws_yigit)
    
    # We leave Ali Can (User ID: 1) and Dr. Elif (User ID: 3) offline (no WebSocket connection)
    
    # 3. Publish Announcement 1: Category = "Exam"
    print("\n--- Publishing Announcement 1: Category 'Exam' ---")
    ann1 = Announcement(
        id=10,
        title="Matematik Vize Sınavı",
        content="Matematik-1 vize sınavı 15 Haziran Pazartesi günü saat 10:00'da yapılacaktır.",
        category="Exam"
    )
    await publisher.notify(ann1)
    
    # Verification:
    # - Ali Can (SMS, [Exam, Event]) -> Should trigger SMS log
    # - Yiğit (Push, [Exam, General]) -> Should trigger Push and Mock WebSocket receive toast
    # - Dr. Elif (Email/Push, [General, Event]) -> Should NOT trigger notification (different category)
    
    print(f"\nYiğit's WebSocket messages received: {len(mock_ws_yigit.sent_messages)}")
    assert len(mock_ws_yigit.sent_messages) == 1, "Yiğit should have received exactly 1 real-time notification!"
    
    # 4. Publish Announcement 2: Category = "General"
    print("\n--- Publishing Announcement 2: Category 'General' ---")
    ann2 = Announcement(
        id=11,
        title="Kampüs Bahar Şenliği İptali",
        content="Hava muhalefeti sebebiyle şenlikler ertelenmiştir.",
        category="General"
    )
    await publisher.notify(ann2)
    
    # Verification:
    # - Ali Can (SMS, [Exam, Event]) -> Should NOT trigger notification
    # - Yiğit (Push, [Exam, General]) -> Should trigger Push (WebSocket)
    # - Dr. Elif (Email/Push, [General, Event]) -> Should trigger Email log, and Push log (noting offline status)
    
    print(f"\nYiğit's WebSocket messages received: {len(mock_ws_yigit.sent_messages)}")
    assert len(mock_ws_yigit.sent_messages) == 2, "Yiğit should have received exactly 2 real-time notifications in total!"
    
    # Cleanup
    ws_manager.disconnect(user_id=2, websocket=mock_ws_yigit)
    print("\n=== ALL OBSERVER AND WEBSOCKET VERIFICATIONS PASSED ===")

if __name__ == "__main__":
    asyncio.run(run_observer_verification())
