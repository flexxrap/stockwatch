import csv
from abc import ABC, abstractmethod

import gspread

from app.core.config import settings


class DataSource(ABC):
    @abstractmethod
    def get_items(self) -> list[dict]:
        """Return stock rows as dicts with sku, name, quantity, threshold."""


class CSVDataSource(DataSource):
    def __init__(self, path: str):
        self.path = path

    def get_items(self) -> list[dict]:
        with open(self.path, newline="", encoding="utf-8") as f:
            return [_parse_row(row) for row in csv.DictReader(f)]


class GoogleSheetsDataSource(DataSource):
    def __init__(self, credentials_file: str, spreadsheet_id: str, worksheet: str):
        self.credentials_file = credentials_file
        self.spreadsheet_id = spreadsheet_id
        self.worksheet = worksheet

    def get_items(self) -> list[dict]:
        client = gspread.service_account(filename=self.credentials_file)
        sheet = client.open_by_key(self.spreadsheet_id).worksheet(self.worksheet)
        return [_parse_row(row) for row in sheet.get_all_records()]


def _parse_row(row: dict) -> dict:
    return {
        "sku": str(row["sku"]),
        "name": str(row["name"]),
        "quantity": int(row["quantity"]),
        "threshold": int(row["threshold"]),
    }


def get_data_source() -> DataSource:
    if settings.data_source == "google_sheets":
        if not (settings.google_sheets_credentials_file and settings.google_sheets_spreadsheet_id):
            raise RuntimeError(
                "google_sheets data source requires GOOGLE_SHEETS_CREDENTIALS_FILE "
                "and GOOGLE_SHEETS_SPREADSHEET_ID"
            )
        return GoogleSheetsDataSource(
            settings.google_sheets_credentials_file,
            settings.google_sheets_spreadsheet_id,
            settings.google_sheets_worksheet,
        )
    return CSVDataSource(settings.csv_path)
