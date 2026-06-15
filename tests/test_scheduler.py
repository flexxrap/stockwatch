from unittest.mock import AsyncMock, MagicMock, patch

from app.services.scheduler import run_scheduled_check


async def test_run_scheduled_check_sends_report():
    mock_source = MagicMock()
    mock_source.get_items.return_value = [
        {"sku": "A1", "name": "Widget", "quantity": 5, "threshold": 10},
    ]

    with patch("app.services.check.get_data_source", return_value=mock_source):
        with patch("app.services.scheduler.get_notifier") as mock_get_notifier:
            mock_notifier = mock_get_notifier.return_value
            mock_notifier.send = AsyncMock()

            await run_scheduled_check()

            mock_notifier.send.assert_awaited_once()
            report = mock_notifier.send.call_args[0][0]
            assert "Widget" in report
