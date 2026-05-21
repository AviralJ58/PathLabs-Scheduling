from datetime import datetime
from typing import Optional
from zoneinfo import ZoneInfo

from pydantic import BaseModel, ConfigDict, field_serializer

from app.core.config import settings
from app.models.scan import ScanType


def _clinic_isoformat(value: datetime) -> str:
    if value.tzinfo is None:
        value = value.replace(tzinfo=ZoneInfo(settings.APP_TIMEZONE))
    return value.astimezone(ZoneInfo(settings.APP_TIMEZONE)).isoformat()


class BookSlotRequest(BaseModel):
    patient_name: str
    scan_type: ScanType
    phone_number: str


class BookSlotSuccess(BaseModel):
    success: bool = True
    token_number: int
    spoken_token: str
    reporting_time: datetime
    spoken_reporting_time: str
    scan_type: ScanType

    @field_serializer("reporting_time")
    def serialize_reporting_time(self, value: datetime) -> str:
        return _clinic_isoformat(value)


class BookSlotFailure(BaseModel):
    success: bool = False
    reason: str


class DashboardSummary(BaseModel):
    total_bookings: int
    completed_bookings: int
    paid_bookings: int
    pending_bookings: int


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_name: str
    phone_number: str
    scan_type: ScanType
    token_number: int
    reporting_time: datetime
    spoken_token: str
    spoken_reporting_time: str
    is_paid: bool
    is_completed: bool
    reminder_sent: bool = False
    reminder_sent_at: Optional[datetime] = None
    reminder_execution_id: Optional[str] = None
    created_at: datetime

    @field_serializer("reporting_time", "created_at", "reminder_sent_at")
    def serialize_datetime(self, value: datetime) -> str:
        if value is None:
            return None
        return _clinic_isoformat(value)
