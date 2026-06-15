from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str

    data_source: str = "csv"
    csv_path: str = "data/stock.csv"

    google_sheets_credentials_file: str | None = None
    google_sheets_spreadsheet_id: str | None = None
    google_sheets_worksheet: str = "Stock"

    telegram_bot_token: str | None = None
    telegram_chat_id: str | None = None

    report_hour: int = 9
    report_minute: int = 0

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
