from typing import List
from src.domain.interfaces import ISubject, IObserver
from src.domain.models import Announcement, Student, Teacher
from src.infrastructure.logger import Logger

class AnnouncementPublisher(ISubject):
    """
    Concrete Subject (Publisher) that maintains a list of observers
    and notifies them when a new announcement is published.
    """
    def __init__(self):
        self._observers: List[IObserver] = []
        self.logger = Logger()

    def attach(self, observer: IObserver) -> None:
        if observer not in self._observers:
            self._observers.append(observer)
            self.logger.info(f"[Publisher] Attached observer: {getattr(observer, 'name', 'Unknown')}")

    def detach(self, observer: IObserver) -> None:
        if observer in self._observers:
            self._observers.remove(observer)
            self.logger.info(f"[Publisher] Detached observer: {getattr(observer, 'name', 'Unknown')}")

    async def notify(self, announcement: Announcement) -> None:
        self.logger.info(f"[Publisher] Publishing announcement '{announcement.title}' (Category: {announcement.category}). Notifying {len(self._observers)} observers...")
        for observer in self._observers:
            await observer.update(announcement)

def get_seed_users() -> List[IObserver]:
    """
    Generates initial seed users (students/teachers) with different preferences.
    """
    # Student 1: Ali Can, prefers SMS, interested in Exam and Event categories
    ali = Student(
        id=1,
        name="Ali Can",
        email="alican@ogrenci.edu.tr",
        phone="+905551111111",
        preferences={
            "channels": ["sms"],
            "categories": ["Exam", "Event"]
        },
        student_no="220101001"
    )

    # Student 2: Yiğit, prefers PUSH (WebSocket), interested in Exam and General categories
    yigit = Student(
        id=2,
        name="Yiğit Yılmaz",
        email="yigit@ogrenci.edu.tr",
        phone="+905552222222",
        preferences={
            "channels": ["push"],
            "categories": ["Exam", "General"]
        },
        student_no="220101002"
    )

    # Student 3: Merve Demir, prefers Email, interested in Event and General
    merve = Student(
        id=3,
        name="Merve Demir",
        email="merve.demir@ogrenci.bakircay.edu.tr",
        phone="+905554444444",
        preferences={
            "channels": ["email"],
            "categories": ["Event", "General"]
        },
        student_no="220101003"
    )

    # Student 4: Caner Polat, prefers Push and SMS, interested in Exam, Event and General
    caner = Student(
        id=4,
        name="Caner Polat",
        email="caner.polat@ogrenci.bakircay.edu.tr",
        phone="+905555555555",
        preferences={
            "channels": ["push", "sms"],
            "categories": ["Exam", "Event", "General"]
        },
        student_no="220101004"
    )

    # Student 5: Buse Kaya, prefers Email and SMS, interested in Exam and Event
    buse = Student(
        id=5,
        name="Buse Kaya",
        email="buse.kaya@ogrenci.bakircay.edu.tr",
        phone="+905556666666",
        preferences={
            "channels": ["email", "sms"],
            "categories": ["Exam", "Event"]
        },
        student_no="220101005"
    )

    # Teacher 1: Dr. Elif Yılmaz
    elif_hoca = Teacher(
        id=6,
        name="Dr. Elif Yılmaz",
        email="elif.yilmaz@bakircay.edu.tr",
        phone="+905553333333",
        preferences={
            "channels": ["email", "push"],
            "categories": ["General", "Event"]
        },
        department="Bilgisayar Mühendisliği"
    )

    # Teacher 2: Prof. Dr. Kemal Arslan
    kemal_hoca = Teacher(
        id=7,
        name="Prof. Dr. Kemal Arslan",
        email="kemal.arslan@bakircay.edu.tr",
        phone="+905557777777",
        preferences={
            "channels": ["email"],
            "categories": ["Exam", "General"]
        },
        department="Yazılım Mühendisliği"
    )

    return [ali, yigit, merve, caner, buse, elif_hoca, kemal_hoca]
