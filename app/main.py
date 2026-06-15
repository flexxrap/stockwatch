from fastapi import FastAPI

from app.api import stockwatch

app = FastAPI(title="StockWatch")

app.include_router(stockwatch.router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
