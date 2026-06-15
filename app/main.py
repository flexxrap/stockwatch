from contextlib import asynccontextmanager

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from fastapi import FastAPI

from app.api import stockwatch
from app.core.config import settings
from app.services.scheduler import run_scheduled_check

scheduler = AsyncIOScheduler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler.add_job(
        run_scheduled_check,
        "cron",
        hour=settings.report_hour,
        minute=settings.report_minute,
    )
    scheduler.start()
    yield
    scheduler.shutdown()


app = FastAPI(title="StockWatch", lifespan=lifespan)

app.include_router(stockwatch.router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
