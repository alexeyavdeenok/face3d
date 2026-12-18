from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timezone
from math import isfinite
from pathlib import Path
from tempfile import gettempdir
from threading import Event
from time import monotonic

from face3d.domain.enums import JobStatus

from face3d.application.dto.generation_dto import (
    CropRectDto,
    GenerationRequestDto,
    GenerationResultDto,
)

from face3d.application.dto.history_dto import (
    HistoryRecordDto,
    HistoryFiltersDto,
    HistoryFilterOptionsDto,
    HistorySort,
)

from face3d.application.dto.settings_dto import (
    SettingDto,
    SettingValue,
    SwitchSettingDto,
    SliderSettingDto,
    ComboSettingDto,
)

from face3d.application.dto.export_dto import (
    ExportResultDto,
    ExportStatus,
)

from face3d.application.dto.ui_state_dto import (
    UiStateDto,
)

from face3d.ui.mocks.record_storage import (
    MockRecordStorage,
)


# ==========================================
# Generation API
# ==========================================


class MockGenerationApi:
    """Имитация процесса реконструкции лица."""

    def __init__(
        self,
        storage: MockRecordStorage,
        force_error: bool = False,
        delay: float = 2.0,
    ) -> None:
        if not isfinite(delay) or delay < 0:
            raise ValueError(
                "Generation delay must be non-negative and finite"
            )

        self._storage = storage

        self.force_error = force_error
        self.delay = delay

    def add_photos(
        self,
        current_photos: list[str],
        new_sources: list[str],
    ) -> list[str]:
        result = list(current_photos)

        for source in new_sources:
            if source and source not in result:
                result.append(source)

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
        crop_rect: CropRectDto | None = None,
    ) -> str:
        """Мок не изменяет исходное изображение."""

        return target

    def start_generation(
        self,
        request: GenerationRequestDto,
        *,
        cancel: Event | None = None,
    ) -> GenerationResultDto:

        started_at = monotonic()
        created_at = datetime.now(timezone.utc)

        # Если токен не передан, создаём локальный.
        # Он принадлежит только текущей операции.
        cancel_event = (
            cancel
            if cancel is not None
            else Event()
        )

        # Event.wait позволяет прервать ожидание
        # без активного опроса состояния.
        if cancel_event.wait(self.delay):
            return self._cancelled_result()

        record_id = self._storage.next_id()

        if self.force_error or not request.photo_urls:
            result = GenerationResultDto(
                status=JobStatus.FAILED,
                record_id=record_id,
                info_text=(
                    "Не удалось завершить реконструкцию. "
                    "Проверьте фотографии и параметры."
                ),
                error_code="GENERATION_FAILED",
            )

        else:
            result = GenerationResultDto(
                status=JobStatus.DONE,
                record_id=record_id,
                info_text=(
                    "Реконструкция завершена. "
                    f"Фотографий: {len(request.photo_urls)}. "
                    f"Параметров: {len(request.parameters)}."
                ),
                preview_url=request.photo_urls[0],
                model_path=None,
            )

        record = HistoryRecordDto(
            id=record_id,
            created_at=created_at,
            status=result.status,
            duration_seconds=monotonic() - started_at,
            preview_url=result.preview_url,
            model_path=result.model_path,
            info_text=result.info_text,
        )

        # Последняя проверка перед сохранением.
        # После этой точки операция считается завершённой.
        if cancel_event.is_set():
            return self._cancelled_result()

        self._storage.add(record)

        return result

    @staticmethod
    def _cancelled_result() -> GenerationResultDto:
        return GenerationResultDto(
            status=JobStatus.CANCELLED,
            info_text="Реконструкция отменена.",
        )


# ==========================================
# History API
# ==========================================


class MockHistoryApi:
    """Работа с тестовой историей реконструкций."""

    def __init__(
        self,
        storage: MockRecordStorage,
    ) -> None:
        self._storage = storage

    def list_records(
        self,
        filters: HistoryFiltersDto | None = None,
    ) -> list[HistoryRecordDto]:

        filters = filters or HistoryFiltersDto()

        records = [
            record
            for record in self._storage.list_all()
            if (
                filters.status is None
                or record.status == filters.status
            )
            and (
                filters.date is None
                or record.created_at.astimezone().date()
                == filters.date
            )
        ]

        if filters.sort == HistorySort.DURATION:
            records.sort(
                key=lambda record: record.duration_seconds
            )

        elif filters.sort == HistorySort.OLDEST:
            records.sort(
                key=lambda record: record.created_at
            )

        else:
            records.sort(
                key=lambda record: record.created_at,
                reverse=True,
            )

        return records

    def get_filter_options(
        self,
    ) -> HistoryFilterOptionsDto:

        records = self._storage.list_all()

        available_statuses = {
            record.status
            for record in records
        }

        statuses = tuple(
            status
            for status in JobStatus
            if status in available_statuses
        )

        dates = tuple(
            sorted(
                {
                    record.created_at.astimezone().date()
                    for record in records
                },
                reverse=True,
            )
        )

        return HistoryFilterOptionsDto(
            statuses=statuses,
            dates=dates,
        )

    def get_record(
        self,
        record_id: str,
    ) -> HistoryRecordDto | None:

        return self._storage.get(record_id)

    def delete_record(
        self,
        record_id: str,
    ) -> bool:

        return self._storage.delete(record_id)


# ==========================================
# Settings API
# ==========================================


class MockSettingsApi:
    """Тестовая реализация настроек реконструкции."""

    def __init__(self) -> None:

        self._defaults: tuple[SettingDto, ...] = (
            SliderSettingDto(
                key="mesh_stride",
                title="Шаг сетки",
                value=2.0,
                minimum=1.0,
                maximum=8.0,
            ),
            SliderSettingDto(
                key="max_depth_jump",
                title="Максимальный перепад глубины",
                value=0.1,
                minimum=0.0,
                maximum=0.2,
            ),
            SliderSettingDto(
                key="focal_length_px",
                title="Фокусное расстояние (0 — авто)",
                value=0.0,
                minimum=0.0,
                maximum=1000.0,
            ),
            SliderSettingDto(
                key="hfov_deg",
                title="Угол обзора камеры, °",
                value=70.0,
                minimum=30.0,
                maximum=120.0,
            ),
            SliderSettingDto(
                key="depth_range",
                title="Диапазон глубины",
                value=0.6,
                minimum=0.1,
                maximum=1.5,
            ),
            SliderSettingDto(
                key="min_face_pixels",
                title="Минимальная площадь маски",
                value=100.0,
                minimum=10.0,
                maximum=1000.0,
            ),
            SliderSettingDto(
                key="brightness",
                title="Яркость вершин",
                value=0.4,
                minimum=0.1,
                maximum=1.0,
            ),
            SliderSettingDto(
                key="contrast",
                title="Контраст вершин",
                value=1.3,
                minimum=0.5,
                maximum=2.5,
            ),
            SliderSettingDto(
                key="gamma",
                title="Гамма вершин",
                value=1.1,
                minimum=0.5,
                maximum=2.0,
            ),
        )

        self._items: list[SettingDto] = list(
            self._defaults
        )

    def get_settings(self) -> list[SettingDto]:
        return list(self._items)

    def update_setting(
        self,
        key: str,
        value: SettingValue,
    ) -> list[SettingDto]:

        for index, item in enumerate(self._items):
            if item.key != key:
                continue

            updated = self._update_item(
                item,
                value,
            )

            self._items[index] = updated

            return self.get_settings()

        raise KeyError(key)

    @staticmethod
    def _update_item(
        item: SettingDto,
        value: SettingValue,
    ) -> SettingDto:

        if isinstance(item, SwitchSettingDto):
            if not isinstance(value, bool):
                raise ValueError(
                    "Expected boolean value"
                )

            return replace(
                item,
                value=value,
            )

        if isinstance(item, SliderSettingDto):
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
            ):
                raise ValueError(
                    "Expected numeric value"
                )

            numeric_value = float(value)

            if not isfinite(numeric_value):
                raise ValueError(
                    "Slider value must be finite"
                )

            normalized = max(
                item.minimum,
                min(
                    item.maximum,
                    numeric_value,
                ),
            )

            return replace(
                item,
                value=normalized,
            )

        if isinstance(item, ComboSettingDto):
            if not isinstance(value, str):
                raise ValueError(
                    "Expected stable option value"
                )

            available_values = {
                option.value
                for option in item.options
            }

            if value not in available_values:
                raise ValueError(
                    f"Invalid option value: {value}"
                )

            return replace(
                item,
                value=value,
            )

        raise TypeError(
            f"Unsupported setting type: {type(item).__name__}"
        )

    def reset_settings(self) -> list[SettingDto]:
        self._items = list(self._defaults)

        return self.get_settings()


# ==========================================
# Preview API
# ==========================================


class MockPreviewApi:
    """Имитирует открытие фотографий и 3D-моделей."""

    def __init__(self) -> None:
        self.last_opened_photo: str | None = None

        self.last_opened_record: (
            HistoryRecordDto | None
        ) = None

    def open_photo_preview(
        self,
        photo_url: str,
    ) -> None:

        if not photo_url:
            raise ValueError(
                "Photo URL is empty"
            )

        self.last_opened_photo = photo_url

    def open_record_preview(
        self,
        record: HistoryRecordDto,
    ) -> None:

        if record.status != JobStatus.DONE:
            raise ValueError(
                "Результат реконструкции недоступен."
            )

        self.last_opened_record = record


# ==========================================
# Export API
# ==========================================


class MockExportApi:
    """Имитирует экспорт без создания файла на диске."""

    def __init__(self) -> None:
        self.exported: list[ExportResultDto] = []

    def export_record(
        self,
        record: HistoryRecordDto,
        target_path: str | None = None,
    ) -> ExportResultDto:

        if record.status != JobStatus.DONE:
            return ExportResultDto(
                record_id=record.id,
                path=None,
                status=ExportStatus.ERROR,
                error_code="RESULT_NOT_AVAILABLE",
                info_text=(
                    "Результат реконструкции недоступен."
                ),
            )

        path = target_path or str(
            Path(gettempdir())
            / f"face3d_{record.id}.obj"
        )

        result = ExportResultDto(
            record_id=record.id,
            path=path,
            status=ExportStatus.SUCCESS,
            info_text="Тестовый экспорт завершён.",
        )

        self.exported.append(result)

        return result


# ==========================================
# UI State API
# ==========================================


class MockUiStateApi:
    """Хранит состояние UI в оперативной памяти."""

    def __init__(self) -> None:
        self._state = UiStateDto()

    def load_state(self) -> UiStateDto:
        return self._state

    def save_state(
        self,
        state: UiStateDto,
    ) -> None:

        self._state = state