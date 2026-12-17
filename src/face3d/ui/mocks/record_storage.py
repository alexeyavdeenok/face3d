from __future__ import annotations

from threading import RLock

from face3d.application.dto.history_dto import HistoryRecordDto


class MockRecordStorage:
    """Потокобезопасное тестовое хранилище реконструкций."""

    def __init__(
        self,
        records: list[HistoryRecordDto] | None = None,
    ) -> None:
        self._lock = RLock()

        self._records: dict[str, HistoryRecordDto] = {
            record.id: record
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

    def add(self, record: HistoryRecordDto) -> None:
        with self._lock:
            self._records[record.id] = record

    def get(
        self,
        record_id: str,
    ) -> HistoryRecordDto | None:
        with self._lock:
            return self._records.get(record_id)

    def list_all(self) -> list[HistoryRecordDto]:
        with self._lock:
            return list(self._records.values())

    def delete(self, record_id: str) -> bool:
        with self._lock:
            return self._records.pop(
                record_id,
                None,
            ) is not None