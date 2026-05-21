from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI

from app.api.routes import router
from app.bolna_service import BolnaService
from app.db.supabase_client import create_supabase_client
from app.services.reminders import shutdown_scheduler, start_scheduler

from fastapi.middleware.cors import CORSMiddleware

logging.basicConfig(level=logging.INFO)

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.supabase = create_supabase_client()
    app.state.bolna_service = BolnaService()
    await app.state.bolna_service.start()
    start_scheduler()
    yield
    shutdown_scheduler()
    await app.state.bolna_service.close()


app = FastAPI(title="PathLabs Voice AI Scheduling Backend", lifespan=lifespan)
app.include_router(router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
