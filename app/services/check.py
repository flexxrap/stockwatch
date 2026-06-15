from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import StockCheck
from app.services.datasource import get_data_source
from app.services.purchase_order import generate_purchase_order
from app.services.stock import find_low_stock


async def run_stock_check(db: AsyncSession) -> StockCheck:
    items = get_data_source().get_items()
    low_stock = find_low_stock(items)
    purchase_order = generate_purchase_order(low_stock)

    check = StockCheck(low_stock_count=len(low_stock), purchase_order=purchase_order)
    db.add(check)
    await db.commit()
    await db.refresh(check)
    return check
