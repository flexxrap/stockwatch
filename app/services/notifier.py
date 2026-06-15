from abc import ABC, abstractmethod

from aiogram import Bot

from app.core.config import settings


class Notifier(ABC):
    @abstractmethod
    async def send(self, text: str) -> None:
        """Send a notification message."""


class TelegramNotifier(Notifier):
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id

    async def send(self, text: str) -> None:
        bot = Bot(token=self.bot_token)
        try:
            await bot.send_message(chat_id=self.chat_id, text=text)
        finally:
            await bot.session.close()


class LogNotifier(Notifier):
    """Used when Telegram isn't configured - prints instead of sending."""

    async def send(self, text: str) -> None:
        print(f"[notify] {text}")


def get_notifier() -> Notifier:
    if settings.telegram_bot_token and settings.telegram_chat_id:
        return TelegramNotifier(settings.telegram_bot_token, settings.telegram_chat_id)
    return LogNotifier()
