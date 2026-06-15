import csv
from unittest.mock import MagicMock, patch

from app.core.config import settings
from app.services.datasource import CSVDataSource, GoogleSheetsDataSource, get_data_source


def test_csv_datasource_reads_items(tmp_path):
    csv_path = tmp_path / "stock.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["sku", "name", "quantity", "threshold"])
        writer.writeheader()
        writer.writerow({"sku": "A1", "name": "Widget", "quantity": "5", "threshold": "10"})

    items = CSVDataSource(str(csv_path)).get_items()

    assert items == [{"sku": "A1", "name": "Widget", "quantity": 5, "threshold": 10}]


def test_google_sheets_datasource_get_items():
    source = GoogleSheetsDataSource("creds.json", "sheet123", "Stock")

    mock_worksheet = MagicMock()
    mock_worksheet.get_all_records.return_value = [
        {"sku": "A1", "name": "Widget", "quantity": 5, "threshold": 10}
    ]
    mock_spreadsheet = MagicMock()
    mock_spreadsheet.worksheet.return_value = mock_worksheet
    mock_client = MagicMock()
    mock_client.open_by_key.return_value = mock_spreadsheet

    with patch("app.services.datasource.gspread.service_account", return_value=mock_client):
        items = source.get_items()

    assert items == [{"sku": "A1", "name": "Widget", "quantity": 5, "threshold": 10}]
    mock_client.open_by_key.assert_called_once_with("sheet123")
    mock_spreadsheet.worksheet.assert_called_once_with("Stock")


def test_get_data_source_returns_csv_by_default():
    with patch.object(settings, "data_source", "csv"):
        assert isinstance(get_data_source(), CSVDataSource)


def test_get_data_source_returns_google_sheets_when_configured():
    with (
        patch.object(settings, "data_source", "google_sheets"),
        patch.object(settings, "google_sheets_credentials_file", "creds.json"),
        patch.object(settings, "google_sheets_spreadsheet_id", "sheet123"),
    ):
        assert isinstance(get_data_source(), GoogleSheetsDataSource)


def test_get_data_source_raises_when_google_sheets_not_configured():
    with (
        patch.object(settings, "data_source", "google_sheets"),
        patch.object(settings, "google_sheets_credentials_file", None),
        patch.object(settings, "google_sheets_spreadsheet_id", None),
    ):
        try:
            get_data_source()
            assert False, "expected RuntimeError"
        except RuntimeError:
            pass
