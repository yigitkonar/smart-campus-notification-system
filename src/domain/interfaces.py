from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.domain.models import Announcement

class IObserver(ABC):
    """
    Observer interface. Any entity that needs to be notified of new announcements
    must implement this interface.
    """
    @abstractmethod
    async def update(self, announcement: "Announcement") -> None:
        pass

class ISubject(ABC):
    """
    Subject (Publisher) interface. Manages observers and triggers notifications.
    """
    @abstractmethod
    def attach(self, observer: IObserver) -> None:
        pass

    @abstractmethod
    def detach(self, observer: IObserver) -> None:
        pass

    @abstractmethod
    async def notify(self, announcement: "Announcement") -> None:
        pass
