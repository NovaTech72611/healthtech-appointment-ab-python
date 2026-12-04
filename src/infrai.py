import os
import time
from typing import Any

import requests


BASE_URL = "https://api.infrai.cc"
KEY = os.environ.get("INFRAI_API_KEY")


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


def call(method: str, path: str, payload: dict | None = None) -> dict:
    if not KEY:
        raise RuntimeError("Set INFRAI_API_KEY before running the example")
    for attempt in range(4):
        response = requests.request(
            method=method,
            url=f"{BASE_URL}{path}",
            json=payload,
            headers={"Authorization": f"Bearer {KEY}"},
            timeout=20,
        )
        envelope = response.json()
        if not envelope.get("ok"):
            error = envelope.get("error") or {}
            if response.status_code == 429 and attempt < 3:
                retry_after = response.headers.get("Retry-After")
                delay = float(retry_after) if retry_after else 2**attempt
                time.sleep(delay)
                continue
            raise InfraiError(error.get("code", "REQUEST_REJECTED"), error, response.status_code)
        if response.status_code >= 500:
            raise RuntimeError(f"Infrai transport failure: HTTP {response.status_code}")
        return envelope.get("data") or {}
    raise RuntimeError("Infrai request retry budget exhausted")


class Flags:
    def set(self, **fields: Any) -> dict:
        return call("POST", "/v1/flags/set", fields)

    def get_value(self, key: str, user_id: str) -> dict:
        return call("GET", f"/v1/flags/get_value/{key}?user_id={user_id}")


class Infrai:
    def __init__(self) -> None:
        self.flags = Flags()


def auth_user_get(user_id: str) -> dict:
    return call("GET", f"/v1/auth/user/get/{user_id}")


infrai = Infrai()
