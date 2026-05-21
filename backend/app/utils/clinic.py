from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from app.core.config import settings
from app.models.scan import ScanType


SCAN_DURATIONS = {
    ScanType.XRAY: 10,
    ScanType.CTSCAN: 10,
    ScanType.USG: 25,
}


def now_in_clinic_timezone() -> datetime:
    return datetime.now(ZoneInfo(settings.APP_TIMEZONE))


def today_key() -> str:
    return now_in_clinic_timezone().date().isoformat()


def clinic_opening_datetime(day: date | None = None) -> datetime:
    target_day = day or now_in_clinic_timezone().date()
    return datetime.combine(
        target_day,
        time(hour=settings.CLINIC_OPEN_HOUR),
        tzinfo=ZoneInfo(settings.APP_TIMEZONE),
    )


def estimate_reporting_time(scan_type: ScanType, queue_length: int) -> datetime:
    return clinic_opening_datetime() + timedelta(
        minutes=SCAN_DURATIONS[scan_type] * queue_length
    )

