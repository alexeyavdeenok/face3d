from __future__ import annotations

from datetime import datetime
from threading import Event
from time import monotonic
from typing import Any

from face3d.application.api.generation_api import GenerationResult
from face3d.ui.mocks.record_storage import MockRecordStorage


class MockGenerationApi:

    def __init__(
        self,
        storage: MockRecordStorage,
        force_error: bool = False,
        delay: float = 2.0,
    ) -> None:
        self._storage = storage
        self._cancel_event = Event()

        self.force_error = force_error
        self.delay = delay

    def add_photos(
        self,
        current_photos: list[str],
        new_sources: list[str],
    ) -> list[str]:
        result = list(current_photos)

        for source in new_sources:
            uri = str(source)

            if uri and uri not in result:
                result.append(uri)

        return result

    def remove_photo(
        self,
        current_photos: list[str],
        target: str,
    ) -> list[str]:
        return [
            photo
            for photo in current_photos
            if photo != target
        ]

    def crop_photo(
        self,
        target: str,
        crop_rect: dict[str, float] | None = None,
    ) -> str:
        return str(target)

    def start_generation(
        self,
        photo_urls: list[str],
        settings: list[dict[str, Any]],
    ) -> GenerationResult:

        started_at = monotonic()
        record_id = self._storage.next_id()

        cancelled = self._cancel_event.wait(self.delay)
        self._cancel_event.clear()

        if cancelled:
            return {
                "status": "cancelled",
                "record_id": None,
                "info_text": "Реконструкция отменена.",
                "preview_url": None,
                "model_path": None,
                "error_code": None,
            }

        if self.force_error or not photo_urls:
            result: GenerationResult = {
                "status": "error",
                "record_id": record_id,
                "info_text": (
                    "Не удалось завершить реконструкцию. "
                    "Проверьте фотографии и параметры."
                ),
                "preview_url": None,
                "model_path": None,
                "error_code": "GENERATION_FAILED",
            }

        else:
            result = {
                "status": "success",
                "record_id": record_id,
                "info_text": (
                    f"Реконструкция завершена. "
                    f"Фотографий: {len(photo_urls)}. "
                    f"Параметров: {len(settings)}."
                ),
                "preview_url": photo_urls[0],
                "model_path": None,
                "error_code": None,
            }

        self._storage.add({
            "id": record_id,
            "date": datetime.now().strftime("%d.%m.%Y"),
            "status": (
                "Выполнено"
                if result["status"] == "success"
                else "Ошибка"
            ),
            "duration": f"{monotonic() - started_at:.1f}с",
            "imageUrl": result["preview_url"] or "",
            "model_path": result["model_path"],
            "info_text": result["info_text"],
        })

        return result

    def cancel_generation(self) -> None:
        self._cancel_event.set()

from datetime import datetime


class MockHistoryApi:

    def __init__(self, storage: MockRecordStorage) -> None:
        self._storage = storage

    def list_records(
        self,
        filters: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:

        filters = filters or {}

        status = filters.get("status", "Все")
        date = filters.get("date", "Все даты")
        sort = filters.get("sort", "Сначала новые")

        records = [
            record
            for record in self._storage.list_all()
            if (
                status in ("", "Все", None)
                or record["status"] == status
            )
            and (
                date in ("", "Все даты", None)
                or record["date"] == date
            )
        ]

        if sort == "По длительности":
            records.sort(
                key=lambda record: float(
                    record["duration"].rstrip("с")
                )
            )
        else:
            records.sort(
                key=lambda record: (
                    datetime.strptime(
                        record["date"], "%d.%m.%Y"
                    ),
                    int(record["id"]),
                ),
                reverse=sort != "Сначала старые",
            )

        return records

    def get_filter_options(self) -> dict[str, list[str]]:
        records = self._storage.list_all()

        statuses = sorted({
            record["status"]
            for record in records
        })

        dates = sorted(
            {record["date"] for record in records},
            key=lambda date: datetime.strptime(date, "%d.%m.%Y"),
            reverse=True,
        )

        return {
            "status": ["Все", *statuses],
            "date": ["Все даты", *dates],
            "sort": [
                "Сначала новые",
                "Сначала старые",
                "По длительности",
            ],
        }

    def get_record(
        self,
        record_id: str,
    ) -> dict[str, Any] | None:
        return self._storage.get(record_id)

    def delete_record(self, record_id: str) -> bool:
        return self._storage.delete(record_id)

from copy import deepcopy


class MockSettingsApi:

    def __init__(self) -> None:
        self._defaults = [
            {
                "key": "detail",
                "title": "Настройка",
                "variant": "switch",
                "checked": True,
            },
            {
                "key": "strength",
                "title": "Настройка",
                "variant": "slider",
                "sliderValue": 75,
                "sliderFrom": 0,
                "sliderTo": 100,
            },
            {
                "key": "mode",
                "title": "Настройка",
                "variant": "combo",
                "options": [
                    "Режим 1",
                    "Режим 2",
                    "Режим 3",
                ],
                "selectedIndex": 0,
            },
            {
                "key": "smooth",
                "title": "Настройка",
                "variant": "switch",
                "checked": False,
            },
        ]

        self._items = deepcopy(self._defaults)

    def get_settings(self) -> list[dict[str, Any]]:
        return deepcopy(self._items)

    def update_setting(
        self,
        key: str,
        value: Any,
    ) -> list[dict[str, Any]]:

        for item in self._items:
            if item["key"] != key:
                continue

            variant = item["variant"]

            if variant == "switch":
                if not isinstance(value, bool):
                    raise ValueError("Expected boolean value")

                item["checked"] = value

            elif variant == "slider":
                item["sliderValue"] = max(
                    item["sliderFrom"],
                    min(item["sliderTo"], float(value)),
                )

            elif variant == "combo":
                if isinstance(value, str):
                    value = item["options"].index(value)

                if (
                    type(value) is not int
                    or not 0 <= value < len(item["options"])
                ):
                    raise ValueError("Invalid option index")

                item["selectedIndex"] = value

            else:
                raise ValueError(f"Unknown variant: {variant}")

            return self.get_settings()

        raise KeyError(key)

    def reset_settings(self) -> list[dict[str, Any]]:
        self._items = deepcopy(self._defaults)
        return self.get_settings()

class MockPreviewApi:

    def __init__(self) -> None:
        self.last_opened_photo: str | None = None
        self.last_opened_record: dict[str, Any] | None = None

    def open_photo_preview(self, photo_url: str) -> None:
        self.last_opened_photo = str(photo_url)

    def open_record_preview(
        self,
        record: dict[str, Any],
    ) -> None:
        self.last_opened_record = deepcopy(record)

from pathlib import Path
from tempfile import gettempdir

from face3d.application.api.export_api import ExportResult


class MockExportApi:

    def __init__(self) -> None:
        self.exported: list[ExportResult] = []

    def export_record(
        self,
        record: dict[str, Any],
        target_path: str | None = None,
    ) -> ExportResult:

        record_id = str(record["id"])

        path = target_path or str(
            Path(gettempdir()) / f"face3d_{record_id}.obj"
        )

        result: ExportResult = {
            "record_id": record_id,
            "path": path,
            "status": "ok",
        }

        self.exported.append(deepcopy(result))

        return result

class MockUiStateApi:

    def __init__(self) -> None:
        self._state: dict[str, Any] = {
            "active_route": "reconstruction",
            "selected_photo_index": -1,
            "selected_history_id": None,
            "photo_urls": [],
        }

    def load_state(self) -> dict[str, Any]:
        return deepcopy(self._state)

    def save_state(self, state: dict[str, Any]) -> None:
        self._state = deepcopy(state)