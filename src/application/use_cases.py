from src.domain.models import Announcement
from src.application.observer import AnnouncementPublisher

class PublishAnnouncementUseCase:
    """
    Application service that coordinates publishing an announcement
    and triggering observers to send notifications.
    """
    def __init__(self, publisher: AnnouncementPublisher):
        self.publisher = publisher

    async def execute(self, title: str, content: str, category: str, author: str = "Academician") -> Announcement:
        # Create Announcement instance
        announcement = Announcement(
            id=1,  # A simulated incremental ID for now
            title=title,
            content=content,
            category=category,
            author=author
        )
        
        # Publish and notify observers asynchronously
        await self.publisher.notify(announcement)
        return announcement
