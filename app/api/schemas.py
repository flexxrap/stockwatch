import datetime

from pydantic import BaseModel, ConfigDict


class PurchaseOrderItem(BaseModel):
    sku: str
    name: str
    quantity: int
    threshold: int
    order_quantity: int


class StockCheckOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    low_stock_count: int
    purchase_order: list[PurchaseOrderItem]
    created_at: datetime.datetime
