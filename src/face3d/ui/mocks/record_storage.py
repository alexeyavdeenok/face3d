from __future__ import annotations

from copy import deepcopy
from threading import RLock
from typing import Any


class MockRecordStorage:

    def __init__(
        self,
        records: list[dict[str, Any]] | None = None,
    ) -> None:
        self._lock = RLock()

        self._records = {
            str(record["id"]): deepcopy(record)
            for record in (records or [])
        }

        self._counter = max(
            (
                int(key)
                for key in self._records
                if key.isdigit()
            ),
            default=105,
        )

    def next_id(self) -> str:
        with self._lock:
            self._counter += 1
            return str(self._counter)

    def add(self, record: dict[str, Any]) -> None:
        with self._lock:
            self._records[str(record["id"])] = deepcopy(record)

    def get(self, record_id: str) -> dict[str, Any] | None:
        with self._lock:
            record = self._records.get(str(record_id))
            return deepcopy(record)

    def list_all(self) -> list[dict[str, Any]]:
        with self._lock:
            return deepcopy(list(self._records.values()))

    def delete(self, record_id: str) -> bool:
        with self._lock:
            return self._records.pop(str(record_id), None) is not None