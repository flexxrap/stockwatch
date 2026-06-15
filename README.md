# StockWatch

Мониторинг остатков с автозаказом: читает таблицу остатков (Google Sheets или
CSV), находит позиции ниже порога, формирует заявку на закупку и шлёт отчёт в
Telegram по расписанию.

## Status

- [ ] Phase 1 - data source + threshold check
- [ ] Phase 2 - purchase order generation + check history
- [ ] Phase 3 - scheduler + Telegram reports + CI/CD

## Stack

Python 3.12, FastAPI, gspread (Google Sheets), APScheduler, aiogram,
PostgreSQL (SQLAlchemy async), pytest, Docker.
