from datetime import datetime
from zoneinfo import ZoneInfo

from supabase import Client

from app.core.config import settings
from app.models.scan import ScanType
from app.services.notifications import send_whatsapp_confirmation
from app.utils.clinic import today_key
from app.utils.hindi import hindi_spoken_number, spoken_hindi_time


def _first_row(response) -> dict | None:
    if not response.data:
        return None
    if isinstance(response.data, list):
        return response.data[0] if response.data else None
    return response.data


def _add_spoken_fields(db: Client, booking: dict) -> dict:
    reporting_time = datetime.fromisoformat(booking["reporting_time"].replace("Z", "+00:00"))
    spoken_token = hindi_spoken_number(booking["token_number"])
    spoken_reporting_time = spoken_hindi_time(reporting_time)

    response = (
        db.table("bookings")
        .update(
            {
                "spoken_token": spoken_token,
                "spoken_reporting_time": spoken_reporting_time,
            }
        )
        .eq("id", booking["id"])
        .execute()
    )
    updated_booking = get_booking(db, booking["id"])
    return updated_booking or _first_row(response) or {
        **booking,
        "spoken_token": spoken_token,
        "spoken_reporting_time": spoken_reporting_time,
    }


def create_booking(db: Client, patient_name: str, phone_number: str, scan_type: ScanType) -> dict | None:
    response = db.rpc(
        "create_booking_slot",
        {
            "p_patient_name": patient_name,
            "p_phone_number": phone_number,
            "p_scan_type": scan_type.value,
            "p_booking_date": today_key(),
            "p_clinic_opening_hour": settings.CLINIC_OPEN_HOUR,
            "p_daily_limit": settings.DAILY_BOOKING_LIMIT,
            "p_timezone": settings.APP_TIMEZONE,
        },
    ).execute()

    booking = _first_row(response)
    if booking is None:
        return None

    booking = _add_spoken_fields(db, booking)
    send_whatsapp_confirmation(
        phone_number,
        f"Token {booking['token_number']} for {scan_type.value}. Please report at {booking['spoken_reporting_time']}.",
    )
    return booking


def get_dashboard_summary(db: Client) -> dict:
    today = today_key()

    total = db.table("bookings").select("id", count="exact").eq("booking_date", today).execute().count or 0
    completed = (
        db.table("bookings")
        .select("id", count="exact")
        .eq("booking_date", today)
        .eq("is_completed", True)
        .execute()
        .count
        or 0
    )
    paid = (
        db.table("bookings")
        .select("id", count="exact")
        .eq("booking_date", today)
        .eq("is_paid", True)
        .execute()
        .count
        or 0
    )

    return {
        "total_bookings": total,
        "completed_bookings": completed,
        "paid_bookings": paid,
        "pending_bookings": total - completed,
    }


def get_queue(db: Client, scan_type: ScanType) -> list[dict]:
    response = (
        db.table("bookings")
        .select("*")
        .eq("booking_date", today_key())
        .eq("scan_type", scan_type.value)
        .order("reporting_time")
        .order("token_number")
        .execute()
    )
    return response.data or []


def get_booking(db: Client, booking_id: int) -> dict | None:
    response = db.table("bookings").select("*").eq("id", booking_id).limit(1).execute()
    return _first_row(response)


def mark_paid(db: Client, booking_id: int) -> dict | None:
    db.table("bookings").update({"is_paid": True}).eq("id", booking_id).execute()
    return get_booking(db, booking_id)


def mark_completed(db: Client, booking_id: int) -> dict | None:
    db.table("bookings").update({"is_completed": True}).eq("id", booking_id).execute()
    return get_booking(db, booking_id)


def mark_reminder_sent(db: Client, booking_id: int, execution_id: str) -> dict | None:
    db.table("bookings").update(
        {
            "reminder_sent": True,
            "reminder_sent_at": datetime.now(ZoneInfo(settings.APP_TIMEZONE)).isoformat(),
            "reminder_execution_id": execution_id,
        }
    ).eq("id", booking_id).execute()
    return get_booking(db, booking_id)
