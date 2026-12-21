from __future__ import annotations

from collections.abc import Callable
from typing import Any

from face3d.domain.enums import JobStatus

from face3d.application.api.generation_api import GenerationApi
from face3d.application.api.settings_api import SettingsApi
from face3d.application.api.history_api import HistoryApi
from face3d.application.api.preview_api import PreviewApi
from face3d.application.api.export_api import ExportApi

from face3d.application.dto.generation_dto import (
    CropRectDto,
    GenerationRequestDto,
    GenerationResultDto,
)

from face3d.application.dto.history_dto import HistoryRecordDto
from face3d.application.dto.export_dto import ExportStatus

from face3d.ui.mappers.settings_mapper import (
    setting_value_from_qml,
    settings_to_generation_parameters,
)

from face3d.ui.state.main_screen_store import (
    MainScreenStore,
    GenerationStatus,
)

from face3d.ui.state.settings_store import SettingsStore

from face3d.ui.view_interfaces.generation_view_interface import (
    GenerationViewInterface,
)

from face3d.ui.workers.generation_executor import (
    GenerationExecutor,
)


class GenerationPresenter:

    def __init__(
        self,
        view: GenerationViewInterface,
        generation_api: GenerationApi,
        settings_api: SettingsApi,
        history_api: HistoryApi,
        preview_api: PreviewApi,
        export_api: ExportApi,
        executor: GenerationExecutor,
        screen_store: MainScreenStore,
        settings_store: SettingsStore,
        navigate_to_history: Callable[[], None],
        save_state: Callable[[], None],
    ) -> None:

        self._view = view

        self._generation_api = generation_api
        self._settings_api = settings_api
        self._history_api = history_api
        self._preview_api = preview_api
        self._export_api = export_api

        self._executor = executor

        self._screen = screen_store
        self._settings = settings_store

        self._navigate_to_history = navigate_to_history
        self._save_state = save_state

        self._last_request: GenerationRequestDto | None = None

        self._pending_export_record: (
            HistoryRecordDto | None
        ) = None

    # ==========================================
    # Инициализация
    # ==========================================

    def initialize(self) -> None:
        try:
            self._settings.set_items(
                self._settings_api.get_settings()
            )

        except Exception as exc:
            self._view.show_error(str(exc))

        self._render()

    def _render(self) -> None:
        self._view.render(
            self._screen,
            self._settings,
        )

    def _state_changed(self) -> None:
        self._render()

        try:
            self._save_state()

        except Exception as exc:
            self._view.show_error(
                f"Не удалось сохранить состояние: {exc}"
            )

    # ==========================================
    # Фотографии
    # ==========================================

    def add_photos(self, sources: list[str]) -> None:
        if self._screen.is_running:
            return

        try:
            photos = self._generation_api.add_photos(
                list(self._screen.photo_urls),
                list(sources),
            )

            self._screen.set_photos(photos)
            self._state_changed()

        except Exception as exc:
            self._view.show_error(str(exc))

    def remove_photo(self, index: int) -> None:
        if self._screen.is_running:
            return

        if not 0 <= index < len(self._screen.photo_urls):
            return

        target = self._screen.photo_urls[index]

        try:
            photos = self._generation_api.remove_photo(
                list(self._screen.photo_urls),
                target,
            )

            self._screen.set_photos(photos)
            self._screen.close_lightbox()

            self._state_changed()

        except Exception as exc:
            self._view.show_error(str(exc))

    def select_photo(self, index: int) -> None:
        if self._screen.is_running:
            return

        if self._screen.select_photo(index):
            self._state_changed()

    # ==========================================
    # Lightbox
    # ==========================================

    def open_photo(self, index: int) -> None:
        if self._screen.open_lightbox(index):
            self._state_changed()

    def close_photo(self) -> None:
        self._screen.close_lightbox()
        self._render()

    def remove_selected_photo(self) -> None:
        self.remove_photo(
            self._screen.selected_photo_index
        )

    # ==========================================
    # Кадрирование
    # ==========================================

    def start_crop(self) -> None:
        if self._screen.is_running:
            return

        if not self._screen.lightbox_open:
            return

        if self._screen.selected_photo is None:
            return

        self._screen.crop_mode = True
        self._render()

    def cancel_crop(self) -> None:
        self._screen.crop_mode = False
        self._render()

    def confirm_crop(
        self,
        crop_rect: dict[str, float] | None = None,
    ) -> None:

        if self._screen.is_running:
            return

        if not self._screen.crop_mode:
            return

        target = self._screen.selected_photo

        if target is None:
            return

        index = self._screen.selected_photo_index

        try:
            rect = (
                CropRectDto(
                    x=float(crop_rect["x"]),
                    y=float(crop_rect["y"]),
                    width=float(crop_rect["width"]),
                    height=float(crop_rect["height"]),
                )
                if crop_rect
                else None
            )

            cropped = self._generation_api.crop_photo(
                target,
                rect,
            )

            photos = list(self._screen.photo_urls)
            photos[index] = cropped

            self._screen.set_photos(photos)
            self._screen.select_photo(index)

            self._screen.crop_mode = False

            if cropped != target:
                # Старый результат и повтор не должны возвращать прежнее фото.
                self._last_request = None
                self._pending_export_record = None
                self._screen.clear_result()

            self._state_changed()

        except Exception as exc:
            self._view.show_error(str(exc))

    # ==========================================
    # Настройки
    # ==========================================

    def update_setting(
        self,
        key: str,
        value: Any,
    ) -> None:

        if self._screen.is_running:
            return

        try:
            setting = self._settings.get_item(key)

            if setting is None:
                raise KeyError(
                    f"Настройка не найдена: {key}"
                )

            normalized_value = setting_value_from_qml(
                setting,
                value,
            )

            items = self._settings_api.update_setting(
                key,
                normalized_value,
            )

            self._settings.set_items(items)
            self._render()

        except Exception as exc:
            self._view.show_error(str(exc))
            self._render()

    def reset_settings(self) -> None:
        if self._screen.is_running:
            return

        try:
            items = self._settings_api.reset_settings()

            self._settings.set_items(items)
            self._render()

        except Exception as exc:
            self._view.show_error(str(exc))

    # ==========================================
    # Генерация
    # ==========================================

    def generate(self) -> None:
        if not self._screen.can_generate:
            return

        if self._executor.is_running:
            return

        try:
            request = GenerationRequestDto(
                photo_urls=tuple(
                    self._screen.photo_urls
                ),
                parameters=settings_to_generation_parameters(
                    self._settings.snapshot()
                ),
            )

            self._last_request = request

            self._start_generation(request)

        except Exception as exc:
            self._view.show_error(str(exc))

    def retry_generation(self) -> None:
        if self._screen.is_running:
            return

        if self._executor.is_running:
            return

        if self._screen.status != GenerationStatus.ERROR:
            return

        request = self._last_request

        if request is None:
            return

        if not request.photo_urls:
            return

        # После удаления обрезанного кадра нельзя вернуть его старым запросом.
        if tuple(self._screen.photo_urls) != request.photo_urls:
            self.generate()
            return

        self._start_generation(request)

    def _start_generation(
        self,
        request: GenerationRequestDto,
    ) -> None:

        self._screen.begin_generation()

        self._pending_export_record = None

        self._render()

        try:
            self._executor.start(
                request=request,
                on_finished=self._on_generation_finished,
                on_error=self._on_generation_error,
            )

        except Exception as exc:
            self._on_generation_error(str(exc))

    def cancel_generation(self) -> None:
        if not self._screen.is_running:
            return

        try:
            self._executor.cancel()

        except Exception as exc:
            self._view.show_error(str(exc))

    def _on_generation_finished(
        self,
        result: GenerationResultDto,
    ) -> None:

        self._screen.finish_generation(result)
        self._state_changed()

    def _on_generation_error(
        self,
        message: str,
    ) -> None:

        result = GenerationResultDto(
            status=JobStatus.FAILED,
            info_text=message,
            error_code="UNEXPECTED_ERROR",
        )

        self._screen.finish_generation(result)
        self._state_changed()

    # ==========================================
    # Получение результата
    # ==========================================

    def _get_result_record(
        self,
    ) -> HistoryRecordDto | None:

        if self._screen.status != GenerationStatus.SUCCESS:
            return None

        result = self._screen.result

        if result is None:
            return None

        record_id = result.record_id

        if record_id is None:
            return None

        record = self._history_api.get_record(
            record_id
        )

        if record is None:
            self._view.show_error(
                "Результат реконструкции не найден."
            )
            return None

        if record.status != JobStatus.DONE:
            self._view.show_error(
                "Результат реконструкции недоступен."
            )
            return None

        return record

    # ==========================================
    # Просмотр результата
    # ==========================================

    def view_result(self) -> None:
        try:
            record = self._get_result_record()

            if record is not None:
                self._preview_api.open_record_preview(
                    record
                )

        except Exception as exc:
            self._view.show_error(str(exc))

    # ==========================================
    # Экспорт
    # ==========================================

    def export_result(self) -> None:
        self._pending_export_record = None

        try:
            record = self._get_result_record()

            if record is None:
                return

            self._pending_export_record = record

            self._view.request_export_path(record)

        except Exception as exc:
            self._pending_export_record = None
            self._view.show_error(str(exc))

    def cancel_export(self) -> None:
        self._pending_export_record = None

    def confirm_export(
        self,
        target_path: str,
    ) -> None:

        record = self._pending_export_record
        self._pending_export_record = None

        if record is None or not target_path:
            return

        try:
            current_record = self._history_api.get_record(
                record.id
            )

            if current_record is None:
                raise RuntimeError(
                    "Результат был удалён."
                )

            if current_record.status != JobStatus.DONE:
                raise RuntimeError(
                    "Результат реконструкции недоступен."
                )

            result = self._export_api.export_record(
                current_record,
                target_path,
            )

            if result.status == ExportStatus.CANCELLED:
                return

            if (
                result.status != ExportStatus.SUCCESS
                or not result.path
            ):
                raise RuntimeError(
                    result.info_text
                    or "Не удалось экспортировать модель."
                )

            self._view.show_message(
                f"Экспорт завершён: {result.path}"
            )

        except Exception as exc:
            self._view.show_error(str(exc))

    # ==========================================
    # Новая реконструкция
    # ==========================================

    def reset_reconstruction(self) -> None:
        """Очищает текущую работу, сохраняя настройки и историю."""
        if self._screen.is_running or self._executor.is_running:
            return

        if self._screen.status not in (
            GenerationStatus.SUCCESS,
            GenerationStatus.ERROR,
        ):
            return

        self._last_request = None
        self._pending_export_record = None
        self._screen.clear_result()
        self._screen.set_photos([])
        self._state_changed()

    # ==========================================
    # Удаление результата
    # ==========================================

    def delete_result(self) -> None:
        if self._screen.is_running:
            return

        try:
            record = self._get_result_record()

            if record is None:
                return

            deleted = self._history_api.delete_record(
                record.id
            )

            if not deleted:
                self._view.show_error(
                    "Не удалось удалить результат."
                )
                return

            self._screen.clear_result()
            self._pending_export_record = None

            self._state_changed()

        except Exception as exc:
            self._view.show_error(str(exc))

    # ==========================================
    # Навигация
    # ==========================================

    def open_history(self) -> None:
        if self._screen.is_running:
            return

        self._screen.close_lightbox()
        self._render()

        self._navigate_to_history()