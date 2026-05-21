# PathLabs Scheduling Frontend

Modern queue dashboard for pathology lab staff.

## Stack

- Next.js 15 App Router
- TypeScript
- Tailwind CSS
- shadcn/ui-style components
- TanStack Query
- Axios

## Setup

```bash
cd frontend
npm install
cp .env.example .env.local
```

Update `.env.local`:

```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

## Run

Start the FastAPI backend first, then run:

```bash
npm run dev
```

Open:

```text
http://localhost:3000
```

## Features

- Dashboard summary cards
- Separate queue panels for `XRAY`, `CTSCAN`, and `USG`
- Polling refresh every 10 seconds
- Mark bookings as paid or completed
- Loading, error, and empty states
- Responsive table layout

## API Routes Used

```text
GET /dashboard-summary
GET /queue/XRAY
GET /queue/CTSCAN
GET /queue/USG
PATCH /booking/{id}/mark-paid
PATCH /booking/{id}/mark-completed
```
