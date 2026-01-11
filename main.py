from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
from typing import List

import models, schemas, auth, tasks, database
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)
app = FastAPI()

@app.post("/register", response_model=schemas.UserResponse)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email exists")
    new_user = models.User(email=user.email, hashed_password=auth.get_password_hash(user.password), role=user.role)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401)
    return {"access_token": auth.create_access_token({"sub": user.email}), "token_type": "bearer"}

@app.post("/events", response_model=schemas.EventResponse)
def create_event(event: schemas.EventCreate, db: Session = Depends(get_db), current_user=Depends(auth.require_role("organizer"))):
    new_event = models.Event(**event.model_dump(), available_tickets=event.total_capacity, organizer_id=current_user.id)
    db.add(new_event)
    db.commit()
    db.refresh(new_event)
    return new_event

@app.get("/events", response_model=List[schemas.EventResponse])
def list_events(db: Session = Depends(get_db)):
    return db.query(models.Event).all()

@app.put("/events/{id}", response_model=schemas.EventResponse)
def update_event(id: int, upd: schemas.EventUpdate, bt: BackgroundTasks, db: Session = Depends(get_db), user=Depends(auth.require_role("organizer"))):
    ev = db.query(models.Event).filter(models.Event.id == id, models.Event.organizer_id == user.id).first()
    if not ev: raise HTTPException(status_code=404)
    for k, v in upd.model_dump(exclude_unset=True).items(): setattr(ev, k, v)
    db.commit()
    emails = [b.user.email for b in ev.bookings]
    if emails: bt.add_task(tasks.notify_event_update, emails, ev.title)
    return ev

@app.post("/bookings", response_model=schemas.BookingResponse)
def book(booking: schemas.BookingCreate, bt: BackgroundTasks, db: Session = Depends(get_db), user=Depends(auth.require_role("customer"))):
    ev = db.query(models.Event).filter(models.Event.id == booking.event_id).first()
    if not ev or ev.available_tickets < booking.tickets_booked: raise HTTPException(status_code=400)
    new_b = models.Booking(user_id=user.id, event_id=ev.id, tickets_booked=booking.tickets_booked)
    ev.available_tickets -= booking.tickets_booked
    db.add(new_b); db.commit(); db.refresh(new_b)
    bt.add_task(tasks.send_booking_confirmation, user.email, ev.title)
    return new_b