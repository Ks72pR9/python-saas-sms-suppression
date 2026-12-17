import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from suppression_service import SmsRequest, Tenant, send_sms


def test_suppressed_recipient_is_not_sent() -> None:
    calls: list[dict[str, object]] = []
    request = SmsRequest(Tenant("tenant-7", "active"), "+15550001111", {"body": "hello"})

    decision, result = send_sms(request, {"+15550001111"}, calls.append)

    assert decision.action == "suppress"
    assert decision.reason == "recipient is on the suppression list"
    assert result is None
    assert calls == []


def test_active_recipient_reaches_sender() -> None:
    calls: list[dict[str, object]] = []
    request = SmsRequest(Tenant("tenant-7", "active"), "+15550002222", {"body": "hello"})

    decision, result = send_sms(request, set(), calls.append)

    assert decision.action == "send"
    assert result is None
    assert calls == [{"body": "hello"}]
