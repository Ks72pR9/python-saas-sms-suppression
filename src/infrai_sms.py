import json
import os
import time
import urllib.error
import urllib.request
from typing import Any


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


class InfraiSms:
    def __init__(self, key: str | None = None, opener: Any = urllib.request.urlopen):
        self.key = key or os.environ["INFRAI_API_KEY"]
        self.opener = opener

    def batch_send(self, payload: dict[str, Any]) -> Any:
        """Call the documented SMS batch endpoint and decode its envelope first."""
        body = json.dumps(payload).encode("utf-8")
        for attempt in range(3):
            request = urllib.request.Request(
                "https://api.infrai.cc/v1/sms/batch/send",
                data=body,
                method="POST",
                headers={
                    "Authorization": f"Bearer {self.key}",
                    "Content-Type": "application/json",
                },
            )
            try:
                with self.opener(request) as response:
                    status = response.status
                    envelope = json.loads(response.read().decode("utf-8"))
            except urllib.error.HTTPError as error:
                status = error.code
                envelope = json.loads(error.read().decode("utf-8"))
            if not envelope.get("ok"):
                if status == 429 and attempt < 2:
                    retry_after = envelope.get("metadata", {}).get("retry_after", 0)
                    time.sleep(float(retry_after or 2**attempt))
                    continue
                raise InfraiError(envelope.get("error", {}).get("code", "UNKNOWN"), envelope.get("error"), status)
            return envelope.get("data")
        raise InfraiError("RATE_LIMITED", "retry budget exhausted", 429)
