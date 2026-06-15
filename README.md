# StockWatch

[![CI](https://github.com/flexxrap/stockwatch/actions/workflows/ci.yml/badge.svg)](https://github.com/flexxrap/stockwatch/actions/workflows/ci.yml)
![Python 3.12](https://img.shields.io/badge/python-3.12-blue)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Мониторинг остатков с автозаказом: читает таблицу остатков (Google Sheets или
CSV), находит позиции ниже порога, формирует заявку на закупку и шлёт отчёт в
Telegram по расписанию.

## Status

- [x] Phase 1 - data source + threshold check
- [x] Phase 2 - purchase order generation + check history
- [x] Phase 3 - scheduler + Telegram reports + CI/CD

## Stack

Python 3.12, FastAPI, gspread (Google Sheets), APScheduler, aiogram,
PostgreSQL (SQLAlchemy async), pytest, Docker.

## How it works

```mermaid
flowchart LR
    CSV[(stock.csv)] -->|read items| App[StockWatch]
    Sheets[(Google Sheet)] -->|read items| App
    App -->|quantity <= threshold?| Low[Low-stock items]
    Low -->|generate order| PO[Purchase order]
    PO -->|save| DB[(PostgreSQL)]
    Client -->|"POST /stockwatch/check"| App
    Client -->|"GET /stockwatch/checks/{id}"| App
    App -->|fetch| DB
    Scheduler[Daily cron] -->|run check + report| App
    App -->|send report| TG[Telegram]
```

A `DataSource` abstraction (`app/services/datasource.py`) provides a uniform
`get_items()` returning `{sku, name, quantity, threshold}` rows, with two
implementations:

- `CSVDataSource` - reads from a local CSV file.
- `GoogleSheetsDataSource` - reads the same columns from a Google Sheet via
  `gspread`.

Which one is used is controlled by `DATA_SOURCE` in `.env` (`csv` or
`google_sheets`). `app/services/stock.py` filters the items down to those at
or below their threshold (`find_low_stock`), and
`app/services/purchase_order.py` turns those into a purchase order - for each
item, order enough to bring stock back up to 2x its threshold
(`generate_purchase_order`). Each check (low-stock items + generated order)
is saved to PostgreSQL.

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

## Daily Telegram report

Every day at `REPORT_HOUR:REPORT_MINUTE` (default `09:00`, server time), the
app runs the same check as `POST /stockwatch/check`, saves it, and sends a
report:

```
⚠️ 2 item(s) low on stock:
- Widget (A1): 5/10, order 15
- Bolt (B1): 2/15, order 28
```

or, if everything is fine:

```
✅ All stock levels are OK.
```

To connect a real Telegram bot:

1. Create a bot via [@BotFather](https://t.me/BotFather) and copy its token.
2. Message the bot, then find your chat id (e.g. via
   [@userinfobot](https://t.me/userinfobot) or the `getUpdates` API).
3. Set `TELEGRAM_BOT_TOKEN=<token>` and `TELEGRAM_CHAT_ID=<chat id>` in `.env`.

If these are not set, the report is printed to the app logs instead
(`app/services/notifier.py: LogNotifier`).

## Running

```bash
cp .env.example .env
docker compose up --build
```

The app is available at `http://localhost:8000`.

## Endpoints

| Method | Path                          | Description                                              |
| ------ | ----------------------------- | --------------------------------------------------------- |
| POST   | `/stockwatch/check`           | Read the data source, find low-stock items, generate and save a purchase order |
| GET    | `/stockwatch/checks/{id}`     | Get a previously saved check                             |
| GET    | `/health`                     | Health check                                             |

### Example

```bash
curl -X POST http://localhost:8000/stockwatch/check
```

```json
{
  "id": 1,
  "low_stock_count": 2,
  "purchase_order": [
    {"sku": "A1", "name": "Widget", "quantity": 5, "threshold": 10, "order_quantity": 15},
    {"sku": "B1", "name": "Bolt", "quantity": 2, "threshold": 15, "order_quantity": 28}
  ],
  "created_at": "2026-06-15T12:00:00Z"
}
```

```bash
curl http://localhost:8000/stockwatch/checks/1
```

## Tests

```bash
docker compose exec app pytest
```

API tests mock the data source (`unittest.mock`), so they don't need a real
CSV file or Google Sheet. The notifier uses `LogNotifier` unless real
Telegram credentials are configured, so no Telegram bot is needed either.

## What I'd improve next

- Track purchase orders through to "ordered" / "received" status instead of
  just generating them.
- Per-item suppliers and lead times, so order quantities account for how long
  restocking actually takes.
- Multiple Google Sheets / warehouses in one check.
