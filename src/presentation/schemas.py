from pydantic import BaseModel, Field

class AnnouncementCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=100, description="Duyuru başlığı")
    content: str = Field(..., min_length=5, description="Duyuru içeriği")
    category: str = Field(..., description="Duyuru kategorisi: Exam, Event, General")
    author: str = Field(default="Academician", description="Duyuruyu yayınlayan kişi/rol")

class UserPreferencesUpdate(BaseModel):
    channels: list[str] = Field(..., description="Tercih edilen kanallar (email, sms, push)")
    categories: list[str] = Field(..., description="Tercih edilen kategoriler (Exam, Event, General)")
