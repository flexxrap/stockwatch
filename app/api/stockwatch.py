from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.schemas import StockCheckOut
from app.db.models import StockCheck
from app.db.session import get_db
from app.services.datasource import get_data_source
from app.services.purchase_order import generate_purchase_order
from app.services.stock import find_low_stock

router = APIRouter(prefix="/stockwatch", tags=["stockwatch"])


@router.post("/check", response_model=StockCheckOut, status_code=201)
async def run_check(db: AsyncSession = Depends(get_db)) -> StockCheck:
    items = get_data_source().get_items()
    low_stock = find_low_stock(items)
    purchase_order = generate_purchase_order(low_stock)

    check = StockCheck(low_stock_count=len(low_stock), purchase_order=purchase_order)
    db.add(check)
    await db.commit()
    await db.refresh(check)
    return check


@router.get("/checks/{check_id}", response_model=StockCheckOut)
async def get_check(check_id: int, db: AsyncSession = Depends(get_db)) -> StockCheck:
    check = await db.get(StockCheck, check_id)
    if check is None:
        raise HTTPException(status_code=404, detail="Check not found")
    return check
