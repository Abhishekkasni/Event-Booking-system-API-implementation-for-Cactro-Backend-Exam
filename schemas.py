from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List

class UserBase(BaseModel):
    email: EmailStr
    role: str = Field(..., pattern="^(organizer|customer)$")

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class EventBase(BaseModel):
    title: str
    description: str
    total_capacity: int = Field(..., gt=0)

class EventCreate(EventBase):
    pass

class EventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    total_capacity: Optional[int] = None

class EventResponse(EventBase):
    id: int
    available_tickets: int
    organizer_id: int
    class Config:
        from_attributes = True

class BookingCreate(BaseModel):
    event_id: int
    tickets_booked: int = Field(..., gt=0)

class BookingResponse(BaseModel):
    id: int
    event_id: int
    user_id: int
    tickets_booked: int
    class Config:
        from_attributes = True