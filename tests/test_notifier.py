from unittest.mock import AsyncMock, patch

from app.core.config import settings
from app.services.notifier import LogNotifier, TelegramNotifier, get_notifier


async def test_log_notifier_prints(capsys):
    notifier = LogNotifier()

    await notifier.send("low stock report")

    assert "low stock report" in capsys.readouterr().out


def test_get_notifier_returns_log_notifier_by_default():
    with patch.object(settings, "telegram_bot_token", None), patch.object(settings, "telegram_chat_id", None):
        assert isinstance(get_notifier(), LogNotifier)


def test_get_notifier_returns_telegram_notifier_when_configured():
    with (
        patch.object(settings, "telegram_bot_token", "test-token"),
        patch.object(settings, "telegram_chat_id", "12345"),
    ):
        assert isinstance(get_notifier(), TelegramNotifier)


async def test_telegram_notifier_sends_message():
    notifier = TelegramNotifier(bot_token="123456:test-token", chat_id="12345")

    with patch("app.services.notifier.Bot") as mock_bot_cls:
        mock_bot = mock_bot_cls.return_value
        mock_bot.send_message = AsyncMock()
        mock_bot.session.close = AsyncMock()

        await notifier.send("low stock report")

        mock_bot.send_message.assert_awaited_once_with(chat_id="12345", text="low stock report")
        mock_bot.session.close.assert_awaited_once()
