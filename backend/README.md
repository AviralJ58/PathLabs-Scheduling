# PathLabs Voice AI Scheduling Backend

Simple FastAPI backend prototype for a Hindi voice AI scheduling agent for pathology labs.

## Features

- Daily global token allocation
- Independent scan queues for `XRAY`, `CTSCAN`, and `USG`
- Reporting time estimates from 9:00 AM clinic opening time
- Maximum 200 bookings per day
- Dashboard summary API
- Queue API per scan type
- Mark booking as paid or completed
- APScheduler reminder job 30 minutes before reporting time
- Placeholder WhatsApp confirmation logging
- Supabase Python client for database access

## Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Update `.env` with your Supabase project URL and API key:

```bash
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_ROLE_KEY=your-service-role-jwt-key-starting-with-eyJ
BOLNA_API_KEY=your-bolna-api-key
BOLNA_BASE_URL=https://api.bolna.ai
BOLNA_REMINDER_AGENT_ID=your-reminder-agent-id
BOLNA_FROM_PHONE_NUMBER=+919999999999
```

Use the legacy `service_role` JWT key from Supabase project settings. It usually starts with `eyJ...`. Do not use `sb_publishable_...` or `sb_secret_...` with this client version.

Then open the Supabase SQL editor and run [sql/supabase_schema.sql](./sql/supabase_schema.sql).

The SQL file also adds reminder tracking columns:

```sql
reminder_sent
reminder_sent_at
reminder_execution_id
```

## Run

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

Open:

```text
http://localhost:8000/docs
```

## API Examples

Book a slot:

```bash
curl -X POST http://localhost:8000/book-slot \
  -H "Content-Type: application/json" \
  -d '{
    "patient_name": "Ramesh Kumar",
    "scan_type": "CTSCAN",
    "phone_number": "+919999999999"
  }'
```

Dashboard summary:

```bash
curl http://localhost:8000/dashboard-summary
```

Queue for a scan type:

```bash
curl http://localhost:8000/queue/XRAY
curl http://localhost:8000/queue/CTSCAN
curl http://localhost:8000/queue/USG
```

Mark paid:

```bash
curl -X PATCH http://localhost:8000/booking/1/mark-paid
```

Mark completed:

```bash
curl -X PATCH http://localhost:8000/booking/1/mark-completed
```

Bolna webhook:

```bash
curl -X POST http://localhost:8000/api/v1/bolna/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "execution_id": "123e4567-e89b-12d3-a456-426614174000",
    "status": "completed"
  }'
```

## Bolna Reminder Calls

Reminder jobs are scheduled 30 minutes before the patient reporting time. When the job runs, the backend calls Bolna:

```http
POST https://api.bolna.ai/call
Authorization: Bearer <BOLNA_API_KEY>
```

Payload:

```json
{
  "agent_id": "your-reminder-agent-id",
  "recipient_phone_number": "+919999999999",
  "from_phone_number": "+919999999999",
  "user_data": {
    "patient_name": "Ramesh Kumar",
    "scan_type": "CTSCAN",
    "spoken_token": "बयालीस",
    "spoken_reporting_time": "सुबह 9 बजकर 30 मिनट"
  }
}
```

The reminder agent can use these variables:

```text
{{patient_name}}
{{scan_type}}
{{spoken_token}}
{{spoken_reporting_time}}
```

Sample logs:

```text
INFO Scheduling reminder booking_id=42 phone=+919999999999 run_at=2026-05-21T09:00:00+05:30 reporting_time=2026-05-21T09:30:00+05:30
INFO Bolna reminder call queued booking_id=42 phone=+919999999999 execution_id=123e4567-e89b-12d3-a456-426614174000 status=queued attempt=1
INFO Reminder status updated booking_id=42 phone=+919999999999 execution_id=123e4567-e89b-12d3-a456-426614174000
```

## Scheduling Rules

- Clinic opens daily at 9:00 AM.
- Maximum 200 bookings per day across all scan types combined.
- Tokens are global and reset daily.
- Each scan type has its own queue.
- Queues run independently, so XRAY, CTSCAN, and USG reporting times are calculated separately.
- Reporting times are never scheduled in the past. If a patient books after the queue's old calculated slot has passed, the next slot starts from the current time rounded up to the next scan-duration boundary.
- Scan durations:
  - `XRAY`: 10 minutes
  - `CTSCAN`: 10 minutes
  - `USG`: 25 minutes

Example: if 3 XRAY bookings already exist, the next XRAY reporting time is 9:30 AM.

## Notes

This version uses the Supabase Python client directly, so SQLAlchemy is not required.

The Supabase client is created once during FastAPI startup and reused through `app.state.supabase`.

The `create_booking_slot` Postgres function in `sql/supabase_schema.sql` handles the concurrency-sensitive part of booking creation. It uses a Postgres advisory transaction lock for the booking date, then allocates the next global token and scan-specific reporting time atomically.
