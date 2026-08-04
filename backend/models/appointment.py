from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime
from bson import ObjectId

class AppointmentBase(BaseModel):
    lawyer_id: Optional[str] = None
    title: str
    description: Optional[str] = None
    event_type: Literal["meeting", "hearing", "deadline", "reminder"] = "meeting"
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    date: Optional[str] = None
    time: Optional[str] = None
    location: Optional[str] = None
    client_name: Optional[str] = None
    type: Optional[str] = None
    status: Literal["scheduled", "completed", "cancelled"] = "scheduled"

class AppointmentCreate(AppointmentBase):
    client_id: Optional[str] = None
    case_id: Optional[str] = None
    reminder_time: Optional[datetime] = None

class Appointment(AppointmentBase):
    id: str = Field(default_factory=lambda: str(ObjectId()), alias="_id")
    client_id: Optional[str] = None
    case_id: Optional[str] = None
    reminder_sent: bool = False
    reminder_time: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}