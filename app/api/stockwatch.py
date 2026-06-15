from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.schemas import StockCheckOut
from app.db.models import StockCheck
from app.db.session import get_db
from app.services.check import run_stock_check

router = APIRouter(prefix="/stockwatch", tags=["stockwatch"])


@router.post("/check", response_model=StockCheckOut, status_code=201)
async def run_check(db: AsyncSession = Depends(get_db)) -> StockCheck:
    return await run_stock_check(db)


@router.get("/checks/{check_id}", response_model=StockCheckOut)
async def get_check(check_id: int, db: AsyncSession = Depends(get_db)) -> StockCheck:
    check = await db.get(StockCheck, check_id)
    if check is None:
        raise HTTPException(status_code=404, detail="Check not found")
    return check
