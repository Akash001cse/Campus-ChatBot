from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from datetime import datetime


# Authentication Models
class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    user_data: dict


# Student Models
class StudentCreate(BaseModel):
    roll_number: str
    password: str
    full_name: str
    department: str
    year: int
    email: EmailStr
    phone: str


class StudentResponse(BaseModel):
    roll_number: str
    full_name: str
    department: str
    year: int
    email: str
    phone: str


# Spell Models
class SpellCreate(BaseModel):
    spell_name: str
    department: str
    year: int
    start_date: datetime
    end_date: datetime
    start_day_order: int = 1
    total_day_orders: int = 5


class SpellResponse(BaseModel):
    id: str
    spell_name: str
    department: str
    year: int
    start_date: datetime
    end_date: datetime
    start_day_order: int
    total_day_orders: int
    is_active: bool


# Timetable Models
class PeriodInfo(BaseModel):
    period: int
    subject: str
    subject_code: str
    faculty: str


class TimetableCreate(BaseModel):
    spell_id: str
    department: str
    year: int
    day_order: int
    periods: List[PeriodInfo]


class TimetableResponse(BaseModel):
    id: str
    spell_id: str
    department: str
    year: int
    day_order: int
    periods: List[PeriodInfo]


# Holiday Models
class HolidayCreate(BaseModel):
    date: datetime
    reason: str
    department: Optional[str] = None
    year: Optional[int] = None


class HolidayResponse(BaseModel):
    id: str
    date: datetime
    reason: str
    department: Optional[str]
    year: Optional[int]


# Day Order Override Models
class DayOrderOverrideCreate(BaseModel):
    target_date: datetime
    override_day_order: int
    reason: str
    department: Optional[str] = None
    year: Optional[int] = None


class DayOrderOverrideResponse(BaseModel):
    id: str
    target_date: datetime
    override_day_order: int
    reason: str
    applied: bool
    department: Optional[str]
    year: Optional[int]


# Notes Models
class NotesUpload(BaseModel):
    department: str
    year: int
    spell: str
    subject: str
    unit: Optional[str] = None
    description: Optional[str] = None


class NotesResponse(BaseModel):
    id: str
    department: str
    year: int
    spell: str
    subject: str
    unit: Optional[str]
    filename: str
    version: int
    description: Optional[str]
    uploaded_at: datetime
    uploaded_by: str


# Notification Models
class NotificationCreate(BaseModel):
    title: str
    message: str
    notification_type: str
    department: Optional[str] = None
    year: Optional[int] = None
    expires_at: Optional[datetime] = None


class NotificationResponse(BaseModel):
    id: str
    title: str
    message: str
    notification_type: str
    department: Optional[str]
    year: Optional[int]
    created_at: datetime
    expires_at: Optional[datetime]
    is_active: bool


# Chatbot Models
class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    intent: Optional[str] = None
    data: Optional[dict] = None
    notifications: Optional[List[dict]] = None
