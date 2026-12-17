import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from infrai_sms import InfraiSms
from suppression_service import SmsRequest, Tenant, send_sms


def main() -> None:
    phone = os.environ.get("DEMO_PHONE", "+15550001111")
    request = SmsRequest(
        tenant=Tenant("acme", "active"),
        phone=phone,
        payload={
            "messages": [
                {"to": phone, "body": "Suppression decision example"},
            ]
        },
    )
    decision, result = send_sms(request, set(), InfraiSms().batch_send)
    print({"action": decision.action, "reason": decision.reason, "result": result})


if __name__ == "__main__":
    main()
