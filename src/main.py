import os
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request

from src.domain.models import Announcement
from src.application.observer import AnnouncementPublisher, get_seed_users
from src.application.use_cases import PublishAnnouncementUseCase
from src.infrastructure.websocket_manager import NotificationWebSocketManager
from src.infrastructure.logger import Logger
from src.presentation.schemas import AnnouncementCreate, UserPreferencesUpdate

app = FastAPI(
    title="Akıllı Kampüs Duyuru ve Bildirim Yönetim Sistemi",
    description="Katmanlı mimari ve tasarım desenleri kullanılarak geliştirilmiş duyuru sistemi.",
    version="1.0.0"
)

# CORS middleware to allow cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize global components
logger = Logger()
publisher = AnnouncementPublisher()
websocket_manager = NotificationWebSocketManager()

# In-memory simple storage for demonstration
announcements_db = []
# Cache seeded users in memory so they persist during app execution
users_db = {user.id: user for user in get_seed_users()}

# Register seeded users as observers
for user in users_db.values():
    publisher.attach(user)

# Setup Templates
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

# Mount static files
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")

@app.get("/", response_class=HTMLResponse)
async def get_index(request: Request):
    """
    Serves the main single-page application dashboard.
    """
    return templates.TemplateResponse(request, "index.html")

@app.get("/api/users")
async def list_users():
    """
    Returns list of seeded users and their subscription preferences.
    """
    return [
        {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "phone": user.phone,
            "preferences": user.preferences,
            "role": "Akademisyen" if user.id == 3 else "Öğrenci",
            "details": getattr(user, "student_no", getattr(user, "department", ""))
        }
        for user in users_db.values()
    ]

@app.put("/api/users/{user_id}/preferences")
async def update_preferences(user_id: int, payload: UserPreferencesUpdate):
    """
    Updates preferences of a specific user. Updates are reflected in real-time
    as they are the exact observer objects attached to the publisher.
    """
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı")
    
    user = users_db[user_id]
    user.preferences = {
        "channels": payload.channels,
        "categories": payload.categories
    }
    logger.info(f"[API] Updated preferences for User {user.name} (ID: {user_id}): {user.preferences}")
    return {"message": "Tercihler başarıyla güncellendi", "preferences": user.preferences}

@app.get("/api/announcements")
async def get_announcements():
    """
    Retrieves all published announcements.
    """
    return announcements_db

@app.post("/api/announcements")
async def create_announcement(payload: AnnouncementCreate):
    """
    Publishes a new announcement. Triggers the Use Case, which notifies the observer list.
    """
    logger.info(f"[API] Received request to publish announcement: '{payload.title}' by {payload.author}")
    use_case = PublishAnnouncementUseCase(publisher)
    
    try:
        # Execute publishing
        announcement = await use_case.execute(
            title=payload.title,
            content=payload.content,
            category=payload.category,
            author=payload.author
        )
        
        # Give it a real database simulated ID
        announcement.id = len(announcements_db) + 1
        announcements_db.append(announcement)
        
        return {
            "message": "Duyuru başarıyla yayınlandı ve ilgililere bildirim gönderildi.",
            "announcement": announcement
        }
    except Exception as e:
        logger.error(f"[API] Error publishing announcement: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int):
    """
    WebSocket endpoint for real-time notification push to clients.
    """
    if user_id not in users_db:
        await websocket.close(code=4003)
        return
        
    await websocket.accept()
    websocket_manager.connect(user_id, websocket)
    
    try:
        # Keep connection open and listen for heartbeat/disconnect
        while True:
            # We don't expect messages from client for now, just keep socket alive
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        websocket_manager.disconnect(user_id, websocket)
    except Exception as e:
        logger.error(f"[WebSocket] Error on user {user_id} socket: {e}")
        websocket_manager.disconnect(user_id, websocket)
