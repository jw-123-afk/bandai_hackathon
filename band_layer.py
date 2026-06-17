from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from threading import Lock
from typing import Any
from uuid import uuid4


class BandLayer:
    """Band collaboration boundary.

    This class intentionally exposes SDK-shaped methods so the simulated
    transport can be replaced later without changing agent code.
    """

    def __init__(self, mode: str = "simulated") -> None:
        self.mode = mode
        self._channels: dict[str, list[dict[str, Any]]] = {}
        self._lock = Lock()

    def post_message(self, channel: str, message: dict[str, Any]) -> dict[str, Any]:
        if self.mode != "simulated":
            return self._post_real_band_message(channel, message)

        structured_message = {
            "id": str(uuid4()),
            "channel": channel,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            **deepcopy(message),
        }

        with self._lock:
            self._channels.setdefault(channel, []).append(structured_message)

        return deepcopy(structured_message)

    def read_messages(self, channel: str) -> list[dict[str, Any]]:
        if self.mode != "simulated":
            return self._read_real_band_messages(channel)

        with self._lock:
            messages = deepcopy(self._channels.get(channel, []))

        return messages

    def clear_channel(self, channel: str) -> None:
        if self.mode != "simulated":
            self._clear_real_band_channel(channel)
            return

        with self._lock:
            self._channels.pop(channel, None)

    def _post_real_band_message(
        self,
        channel: str,
        message: dict[str, Any],
    ) -> dict[str, Any]:
        raise NotImplementedError("Connect the real Band SDK here.")

    def _read_real_band_messages(self, channel: str) -> list[dict[str, Any]]:
        raise NotImplementedError("Connect the real Band SDK here.")

    def _clear_real_band_channel(self, channel: str) -> None:
        raise NotImplementedError("Connect the real Band SDK here.")
