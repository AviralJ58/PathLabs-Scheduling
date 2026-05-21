from datetime import timedelta
import logging
from zoneinfo import ZoneInfo

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.date import DateTrigger
from supabase import Client

from app.bolna_service import BolnaService
from app.core.config import settings
from app.services import bookings
from app.utils.clinic import now_in_clinic_timezone

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler(timezone=settings.APP_TIMEZONE)


def start_scheduler() -> None:
    if not scheduler.running:
        scheduler.start()


def shutdown_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown()


async def trigger_reminder_call(booking: dict, db: Client, bolna_service: BolnaService) -> None:
    booking_id = booking["id"]
    current_booking = bookings.get_booking(db, booking_id)
    if not current_booking:
        logger.warning("Reminder skipped: booking not found booking_id=%s", booking_id)
        return

    if current_booking.get("reminder_sent"):
        logger.info(
            "Reminder skipped: already sent booking_id=%s phone=%s",
            booking_id,
            current_booking.get("phone_number"),
        )
        return

    execution_id = await bolna_service.trigger_outbound_reminder_call(current_booking)
    if execution_id:
        bookings.mark_reminder_sent(db, booking_id, execution_id)
        logger.info(
            "Reminder status updated booking_id=%s phone=%s execution_id=%s",
            booking_id,
            current_booking.get("phone_number"),
            execution_id,
        )
    else:
        logger.error(
            "Reminder failed booking_id=%s phone=%s",
            booking_id,
            current_booking.get("phone_number"),
        )


def schedule_reminder_call(
    booking: dict,
    db: Client,
    bolna_service: BolnaService,
    reporting_time,
) -> None:
    booking_id = booking["id"]
    phone_number = booking["phone_number"]

    if booking.get("reminder_sent"):
        logger.info("Reminder not scheduled: already sent booking_id=%s phone=%s", booking_id, phone_number)
        return

    if reporting_time.tzinfo is None:
        reporting_time = reporting_time.replace(tzinfo=ZoneInfo(settings.APP_TIMEZONE))

    reminder_time = reporting_time - timedelta(minutes=30)
    logger.info(
        "Scheduling reminder booking_id=%s phone=%s run_at=%s reporting_time=%s",
        booking_id,
        phone_number,
        reminder_time.isoformat(),
        reporting_time.isoformat(),
    )

    if reminder_time <= now_in_clinic_timezone():
        scheduler.add_job(
            trigger_reminder_call,
            args=[booking, db, bolna_service],
            id=f"booking-{booking_id}-reminder",
            replace_existing=True,
        )
        return

    scheduler.add_job(
        trigger_reminder_call,
        DateTrigger(run_date=reminder_time),
        args=[booking, db, bolna_service],
        id=f"booking-{booking_id}-reminder",
        replace_existing=True,
    )
