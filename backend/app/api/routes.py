import logging

from fastapi import APIRouter, Depends, HTTPException, Request
from supabase import Client

from app.bolna_service import BolnaService, get_bolna_service
from app.db.supabase_client import get_supabase
from app.models.scan import ScanType
from app.schemas.booking import (
    BookingOut,
    BookSlotFailure,
    BookSlotRequest,
    BookSlotSuccess,
    DashboardSummary,
)
from app.services import bookings
from app.services.reminders import schedule_reminder_call

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/")
def health_check():
    return {"status": "ok"}


@router.post("/book-slot", response_model=BookSlotSuccess | BookSlotFailure)
def book_slot(
    payload: BookSlotRequest,
    db: Client = Depends(get_supabase),
    bolna_service: BolnaService = Depends(get_bolna_service),
):
    booking = bookings.create_booking(
        db,
        patient_name=payload.patient_name,
        phone_number=payload.phone_number,
        scan_type=payload.scan_type,
    )

    if booking is None:
        return BookSlotFailure(reason="SLOTS_FULL")

    booking_out = BookingOut.model_validate(booking)
    schedule_reminder_call(
        booking,
        db,
        bolna_service,
        booking_out.reporting_time,
    )

    return BookSlotSuccess(
        token_number=booking["token_number"],
        spoken_token=booking["spoken_token"],
        reporting_time=booking_out.reporting_time,
        spoken_reporting_time=booking["spoken_reporting_time"],
        scan_type=booking["scan_type"],
    )


@router.get("/dashboard-summary", response_model=DashboardSummary)
def dashboard_summary(db: Client = Depends(get_supabase)):
    return bookings.get_dashboard_summary(db)


@router.get("/queue/{scan_type}", response_model=list[BookingOut])
def queue(scan_type: ScanType, db: Client = Depends(get_supabase)):
    return bookings.get_queue(db, scan_type)


@router.patch("/booking/{booking_id}/mark-paid", response_model=BookingOut)
def mark_paid(booking_id: int, db: Client = Depends(get_supabase)):
    booking = bookings.get_booking(db, booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    return bookings.mark_paid(db, booking_id)


@router.patch("/booking/{booking_id}/mark-completed", response_model=BookingOut)
def mark_completed(booking_id: int, db: Client = Depends(get_supabase)):
    booking = bookings.get_booking(db, booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    return bookings.mark_completed(db, booking_id)


@router.post("/api/v1/bolna/webhook")
async def bolna_webhook(request: Request):
    payload = await request.json()
    logger.info("Bolna webhook received payload=%s", payload)
    return {"success": True}
