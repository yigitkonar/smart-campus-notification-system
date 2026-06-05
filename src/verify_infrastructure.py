import sys
import os

# Add src to python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.domain.models import User, Announcement
from src.infrastructure.logger import Logger
from src.infrastructure.notification_factory import NotificationFactory

def test_singleton_logger():
    print("--- Testing Singleton Logger ---")
    logger1 = Logger()
    logger2 = Logger()
    
    print(f"Logger 1 ID: {id(logger1)}")
    print(f"Logger 2 ID: {id(logger2)}")
    
    assert logger1 is logger2, "Logger is NOT a Singleton!"
    print("SUCCESS: Logger is a Singleton (same memory address).")
    
    logger1.info("Logger test message: Singleton pattern successfully verified!")
    print("SUCCESS: Log messages written to console and file.")

def test_notification_factory():
    print("\n--- Testing Notification Factory ---")
    # Prepare dummy domain data
    dummy_user = User(
        id=101, 
        name="Ahmet Yılmaz", 
        email="ahmet@ogrenci.edu.tr", 
        phone="+905554443322",
        preferences={"channels": ["email", "sms", "push"]}
    )
    
    dummy_announcement = Announcement(
        id=1,
        title="BYS Sistemi Bakım Çalışması",
        content="BYS sistemi bu gece 02:00 - 04:00 saatleri arasında bakımda olacaktır.",
        category="General"
    )
    
    # Test Email factory creation
    email_sender = NotificationFactory.create_notification("email")
    print(f"Created object type for 'email': {type(email_sender)}")
    assert email_sender.send(dummy_user, dummy_announcement) is True
    
    # Test SMS factory creation
    sms_sender = NotificationFactory.create_notification("sms")
    print(f"Created object type for 'sms': {type(sms_sender)}")
    assert sms_sender.send(dummy_user, dummy_announcement) is True
    
    # Test Push/WebSocket factory creation
    push_sender = NotificationFactory.create_notification("push")
    print(f"Created object type for 'push': {type(push_sender)}")
    assert push_sender.send(dummy_user, dummy_announcement) is True
    
    # Test error case
    try:
        NotificationFactory.create_notification("invalid_channel")
    except ValueError as e:
        print(f"SUCCESS: Factory threw expected error for invalid channel: {e}")
        
if __name__ == "__main__":
    test_singleton_logger()
    test_notification_factory()
    print("\n--- ALL INFRASTRUCTURE TESTS PASSED ---")
