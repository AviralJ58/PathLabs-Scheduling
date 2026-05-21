import logging
from typing import Any

import httpx
from fastapi import Request

from app.core.config import settings

logger = logging.getLogger(__name__)


class BolnaService:
    def __init__(self) -> None:
        self._client: httpx.AsyncClient | None = None

    async def start(self) -> None:
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url=settings.BOLNA_BASE_URL.rstrip("/"),
                timeout=httpx.Timeout(20.0, connect=5.0),
                headers={
                    "Authorization": f"Bearer {settings.BOLNA_API_KEY}",
                    "Content-Type": "application/json",
                },
            )

    async def close(self) -> None:
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    async def trigger_outbound_reminder_call(self, booking: dict[str, Any]) -> str | None:
        if (
            not settings.BOLNA_API_KEY
            or not settings.BOLNA_REMINDER_AGENT_ID
        ):
            logger.warning(
                "Bolna reminder skipped: missing config booking_id=%s phone=%s",
                booking.get("id"),
                booking.get("phone_number"),
            )
            return None

        payload = {
            "agent_id": settings.BOLNA_REMINDER_AGENT_ID,
            "recipient_phone_number": booking["phone_number"],
            "user_data": {
                "patient_name": booking["patient_name"],
                "scan_type": booking["scan_type"],
                "spoken_token": booking["spoken_token"],
                "spoken_reporting_time": booking["spoken_reporting_time"],
            },
        }

        last_error: Exception | None = None
        for attempt in range(1, 3):
            try:
                response = await self._post_call(payload)
                data = response.json()
                execution_id = data.get("execution_id")

                logger.info(
                    "Bolna reminder call queued booking_id=%s phone=%s execution_id=%s status=%s attempt=%s",
                    booking.get("id"),
                    booking.get("phone_number"),
                    execution_id,
                    data.get("status"),
                    attempt,
                )
                return execution_id
            except (httpx.TimeoutException, httpx.NetworkError) as exc:
                last_error = exc
                logger.warning(
                    "Transient Bolna error booking_id=%s phone=%s attempt=%s error=%s",
                    booking.get("id"),
                    booking.get("phone_number"),
                    attempt,
                    exc,
                )
            except httpx.HTTPStatusError as exc:
                last_error = exc
                status_code = exc.response.status_code
                logger.warning(
                    "Bolna API error booking_id=%s phone=%s status_code=%s attempt=%s response=%s",
                    booking.get("id"),
                    booking.get("phone_number"),
                    status_code,
                    attempt,
                    exc.response.text,
                )
                if status_code < 500:
                    break

        logger.error(
            "Bolna reminder call failed booking_id=%s phone=%s error=%s",
            booking.get("id"),
            booking.get("phone_number"),
            last_error,
        )
        return None

    async def _post_call(self, payload: dict[str, Any]) -> httpx.Response:
        if self._client is None:
            await self.start()

        assert self._client is not None
        response = await self._client.post("/call", json=payload)
        response.raise_for_status()
        return response


def get_bolna_service(request: Request) -> BolnaService:
    return request.app.state.bolna_service
