# StockWatch

![Python 3.12](https://img.shields.io/badge/python-3.12-blue)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Мониторинг остатков с автозаказом: читает таблицу остатков (Google Sheets или
CSV), находит позиции ниже порога, формирует заявку на закупку и шлёт отчёт в
Telegram по расписанию.

## Status

- [x] Phase 1 - data source + threshold check
- [ ] Phase 2 - purchase order generation + check history
- [ ] Phase 3 - scheduler + Telegram reports + CI/CD

## Stack

Python 3.12, FastAPI, gspread (Google Sheets), APScheduler, aiogram,
PostgreSQL (SQLAlchemy async), pytest, Docker.

## How it works

```mermaid
flowchart LR
    CSV[(stock.csv)] -->|read items| App[StockWatch]
    Sheets[(Google Sheet)] -->|read items| App
    App -->|quantity <= threshold?| Low[Low-stock items]
```

A `DataSource` abstraction (`app/services/datasource.py`) provides a uniform
`get_items()` returning `{sku, name, quantity, threshold}` rows, with two
implementations:

- `CSVDataSource` - reads from a local CSV file.
- `GoogleSheetsDataSource` - reads the same columns from a Google Sheet via
  `gspread`.

Which one is used is controlled by `DATA_SOURCE` in `.env` (`csv` or
`google_sheets`). `app/services/stock.py` then filters the items down to
those at or below their threshold (`find_low_stock`).

## Connecting a real Google Sheet

1. In Google Cloud Console, create a project, enable the **Google Sheets
   API**, and create a service account.
2. Download the service account's JSON key and place it in the project root
   (e.g. `google-credentials.json`) - it's already in `.gitignore`.
3. Share your spreadsheet with the service account's email (Viewer access is
   enough).
4. In `.env`, set `DATA_SOURCE=google_sheets`,
   `GOOGLE_SHEETS_CREDENTIALS_FILE=google-credentials.json`,
   `GOOGLE_SHEETS_SPREADSHEET_ID=<id from the sheet's URL>` and
   `GOOGLE_SHEETS_WORKSHEET=<worksheet name>`.

The sheet/CSV needs columns `sku`, `name`, `quantity`, `threshold` - see
`data/stock.csv` for an example.

## Running

```bash
cp .env.example .env
docker compose up --build
```

The app is available at `http://localhost:8000`.

## Tests

```bash
docker compose exec app pytest
```
