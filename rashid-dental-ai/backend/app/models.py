"""
Database models. Only the minimum personal data needed to follow up on an
appointment request is stored (name, phone, service, preferred date/time,
optional note). No medical/diagnostic content should ever be stored here.
"""
import uuid
from datetime import datetime

from sqlalchemy import Column, String, DateTime, Text
from app.database import Base


def gen_uuid() -> str:
    return str(uuid.uuid4())


class AppointmentRequest(Base):
    __tablename__ = "appointment_requests"

    id = Column(String, primary_key=True, default=gen_uuid)
    reference_code = Column(String, unique=True, index=True, nullable=False)

    patient_name = Column(String, nullable=False)
    phone_number = Column(String, nullable=False)
    service_requested = Column(String, nullable=True)
    preferred_date = Column(String, nullable=True)   # free-text, e.g. "2026-07-20"
    preferred_time = Column(String, nullable=True)    # free-text, e.g. "afternoon"
    note = Column(Text, nullable=True)                # short, non-medical note only

    status = Column(String, default="pending")        # pending | confirmed | cancelled
    created_at = Column(DateTime, default=datetime.utcnow)

    # session_id lets a patient later ask "what's the status of my request?"
    # without exposing it to other patients (never queryable by name/phone alone).
    session_id = Column(String, nullable=True, index=True)
