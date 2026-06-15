import datetime

from sqlalchemy import JSON, DateTime, Integer, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class StockCheck(Base):
    __tablename__ = "stock_checks"

    id: Mapped[int] = mapped_column(primary_key=True)
    low_stock_count: Mapped[int] = mapped_column(Integer)
    purchase_order: Mapped[list] = mapped_column(JSON)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
