from dataclasses import dataclass
from typing import Any, Callable


@dataclass(frozen=True)
class Tenant:
    tenant_id: str
    lifecycle: str


@dataclass(frozen=True)
class SmsRequest:
    tenant: Tenant
    phone: str
    payload: dict[str, Any]


@dataclass(frozen=True)
class SendDecision:
    action: str
    reason: str


def decide_sms(request: SmsRequest, suppressed: set[str]) -> SendDecision:
    """Apply the tenant lifecycle and suppression set before an SMS send."""
    if request.tenant.lifecycle != "active":
        return SendDecision("suppress", "tenant is not active")
    if request.phone in suppressed:
        return SendDecision("suppress", "recipient is on the suppression list")
    return SendDecision("send", "recipient is eligible")


def send_sms(
    request: SmsRequest,
    suppressed: set[str],
    sender: Callable[[dict[str, Any]], Any],
) -> tuple[SendDecision, Any | None]:
    decision = decide_sms(request, suppressed)
    if decision.action == "suppress":
        return decision, None
    return decision, sender(request.payload)
