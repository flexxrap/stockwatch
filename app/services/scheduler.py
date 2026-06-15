from app.db.session import SessionLocal
from app.services.check import run_stock_check
from app.services.notifier import get_notifier
from app.services.report import format_report


async def run_scheduled_check() -> None:
    async with SessionLocal() as db:
        check = await run_stock_check(db)

    report = format_report(check.low_stock_count, check.purchase_order)
    await get_notifier().send(report)
