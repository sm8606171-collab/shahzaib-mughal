import logging
import random
import string

from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AppointmentRequest
from app.schemas import AppointmentCreate, AppointmentOut, AppointmentStatusRequest
from app.config import get_settings

router = APIRouter(prefix="/appointments", tags=["appointments"])
logger = logging.getLogger("appointments")
settings = get_settings()


def _gen_reference_code() -> str:
    return "RDC-" + "".join(random.choices(string.ascii_uppercase + string.digits, k=6))


@router.post("", response_model=AppointmentOut)
def create_appointment(payload: AppointmentCreate, db: Session = Depends(get_db)):
    try:
        ref_code = _gen_reference_code()
        appt = AppointmentRequest(
            reference_code=ref_code,
            patient_name=payload.patient_name,
            phone_number=payload.phone_number,
            service_requested=payload.service_requested,
            preferred_date=payload.preferred_date,
            preferred_time=payload.preferred_time,
            note=payload.note,
            session_id=payload.session_id,
            status="pending",
        )
        db.add(appt)
        db.commit()

        logger.info("appointment created ref=%s", ref_code)  # never log name/phone/note

        return AppointmentOut(
            reference_code=ref_code,
            status="pending",
            message=(
                f"Thanks {payload.patient_name.split()[0]}! Your appointment request "
                f"({ref_code}) has been received. Clinic staff will call you to confirm "
                f"the exact date and time."
            ),
        )
    except Exception as exc:  # noqa: BLE001
        db.rollback()
        logger.exception("failed to create appointment")
        raise HTTPException(status_code=500, detail="Could not save your appointment request. Please try again or call the clinic.") from exc


@router.post("/status", response_model=AppointmentOut)
def check_status(payload: AppointmentStatusRequest, db: Session = Depends(get_db)):
    """
    A patient can only check the status of a request if they know BOTH the
    reference code AND the session_id that created it — this prevents one
    patient from looking up another patient's appointment by guessing codes.
    """
    appt = (
        db.query(AppointmentRequest)
        .filter(
            AppointmentRequest.reference_code == payload.reference_code,
            AppointmentRequest.session_id == payload.session_id,
        )
        .first()
    )
    if not appt:
        raise HTTPException(status_code=404, detail="No matching appointment request found for this session.")

    return AppointmentOut(
        reference_code=appt.reference_code,
        status=appt.status,
        message=f"Your appointment request {appt.reference_code} is currently '{appt.status}'.",
    )


@router.get("/_admin/all")
def admin_list_all(x_admin_key: str = Header(...), db: Session = Depends(get_db)):
    """Internal/admin-only endpoint, protected by a shared secret header."""
    if x_admin_key != settings.ADMIN_API_KEY:
        raise HTTPException(status_code=403, detail="Forbidden")
    rows = db.query(AppointmentRequest).order_by(AppointmentRequest.created_at.desc()).all()
    return [
        {
            "reference_code": r.reference_code,
            "patient_name": r.patient_name,
            "phone_number": r.phone_number,
            "service_requested": r.service_requested,
            "preferred_date": r.preferred_date,
            "preferred_time": r.preferred_time,
            "status": r.status,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in rows
    ]
