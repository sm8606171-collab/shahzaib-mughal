"""
Pydantic request/response schemas with input validation.
"""
import re
from typing import Optional
from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    session_id: Optional[str] = Field(None, description="Existing session id, or null to start a new one")
    message: str = Field(..., min_length=1, max_length=1000)

    @field_validator("message")
    @classmethod
    def strip_message(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("message cannot be empty")
        return v


class SourceRef(BaseModel):
    file: str
    heading: str


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    sources: list[SourceRef] = []
    suggested_questions: list[str] = []
    is_emergency: bool = False
    handoff_offered: bool = False


class AppointmentCreate(BaseModel):
    session_id: Optional[str] = None
    patient_name: str = Field(..., min_length=2, max_length=100)
    phone_number: str = Field(..., min_length=7, max_length=20)
    service_requested: Optional[str] = Field(None, max_length=200)
    preferred_date: Optional[str] = Field(None, max_length=50)
    preferred_time: Optional[str] = Field(None, max_length=50)
    note: Optional[str] = Field(None, max_length=300)

    @field_validator("patient_name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        v = v.strip()
        if not re.match(r"^[A-Za-z\u0600-\u06FF .'-]+$", v):
            raise ValueError("Name contains invalid characters")
        return v

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        v = v.strip()
        if not re.match(r"^[0-9+\-\s()]{7,20}$", v):
            raise ValueError("Phone number format looks invalid")
        return v


class AppointmentOut(BaseModel):
    reference_code: str
    status: str
    message: str


class AppointmentStatusRequest(BaseModel):
    session_id: str
    reference_code: str
