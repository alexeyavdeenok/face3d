from __future__ import annotations

from collections.abc import Callable
from copy import deepcopy
from typing import Any

from face3d.composition.container import Container

from face3d.application.api.generation_api import (
    GenerationResult,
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
        container: Container,
        executor: GenerationExecutor,
        screen_store: MainScreenStore,
        settings_store: SettingsStore,
        navigate_to_history: Callable[[], None],
        save_state: Callable[[], None],
    ) -> None:

        self._view = view
        self._container = container
        self._executor = executor

        self._screen = screen_store
        self._settings = settings_store

        self._navigate_to_history = navigate_to_history
        self._save_state = save_state

        self._last_photos: list[str] = []
        self._last_settings: list[dict[str, Any]] = []

        self._pending_export_record: dict[str, Any] | None = None

    def initialize(self) -> None:
        try:
            self._settings.set_items(
                self._container.settings_api.get_settings()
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

    # ----------------------------------------
    # Фотографии
    # ----------------------------------------

    def add_photos(self, sources: list[str]) -> None:
        if self._screen.is_running:
            return

        try:
            photos = self._container.generation_api.add_photos(
                self._screen.photo_urls,
                sources,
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
            photos = self._container.generation_api.remove_photo(
                self._screen.photo_urls,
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

    # ----------------------------------------
    # Lightbox
    # ----------------------------------------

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

    # ----------------------------------------
    # Кадрирование
    # ----------------------------------------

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
            cropped = self._container.generation_api.crop_photo(
                target,
                crop_rect,
            )

            photos = list(self._screen.photo_urls)
            photos[index] = cropped

            self._screen.set_photos(photos)
            self._screen.select_photo(index)

            self._screen.crop_mode = False

            self._state_changed()

        except Exception as exc:
            self._view.show_error(str(exc))

    # ----------------------------------------
    # Настройки
    # ----------------------------------------

    def update_setting(
        self,
        key: str,
        value: Any,
    ) -> None:

        if self._screen.is_running:
            return

        try:
            items = self._container.settings_api.update_setting(
                key,
                value,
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
            items = self._container.settings_api.reset_settings()

            self._settings.set_items(items)
            self._render()

        except Exception as exc:
            self._view.show_error(str(exc))

    # ----------------------------------------
    # Генерация
    # ----------------------------------------

    def generate(self) -> None:
        if not self._screen.can_generate:
            return

        if self._executor.is_running:
            return

        self._last_photos = list(
            self._screen.photo_urls
        )

        self._last_settings = self._settings.snapshot()

        self._start_generation(
            self._last_photos,
            self._last_settings,
        )

    def retry_generation(self) -> None:
        if self._screen.is_running:
            return

        if self._executor.is_running:
            return

        if self._screen.status != GenerationStatus.ERROR:
            return

        if not self._last_photos:
            return

        # Восстанавливаем входные фотографии
        # предыдущей попытки.
        self._screen.set_photos(self._last_photos)

        self._start_generation(
            self._last_photos,
            self._last_settings,
        )

    def _start_generation(
        self,
        photos: list[str],
        settings: list[dict[str, Any]],
    ) -> None:

        self._screen.begin_generation()
        self._render()

        try:
            self._executor.start(
                photos=list(photos),
                settings=deepcopy(settings),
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
        result: GenerationResult,
    ) -> None:

        self._screen.finish_generation(result)
        self._state_changed()

    def _on_generation_error(
        self,
        message: str,
    ) -> None:

        result: GenerationResult = {
            "status": "error",
            "record_id": None,
            "info_text": message,
            "preview_url": None,
            "model_path": None,
            "error_code": "UNEXPECTED_ERROR",
        }

        self._screen.finish_generation(result)
        self._state_changed()

    # ----------------------------------------
    # Работа с результатом
    # ----------------------------------------

    def _get_result_record(
        self,
    ) -> dict[str, Any] | None:

        if self._screen.status != GenerationStatus.SUCCESS:
            return None

        result = self._screen.result

        if result is None:
            return None

        record_id = result.get("record_id")

        if record_id is None:
            return None

        record = self._container.history_api.get_record(
            record_id
        )

        if record is None:
            self._view.show_error(
                "Результат реконструкции не найден."
            )

        return record

    def view_result(self) -> None:
        try:
            record = self._get_result_record()

            if record is not None:
                self._container.preview_api.open_record_preview(
                    record
                )

        except Exception as exc:
            self._view.show_error(str(exc))

    def export_result(self) -> None:
        try:
            record = self._get_result_record()

            if record is None:
                return

            self._pending_export_record = deepcopy(record)

            self._view.request_export_path(record)

        except Exception as exc:
            self._pending_export_record = None
            self._view.show_error(str(exc))

    def cancel_export(self) -> None:
        self._pending_export_record = None

    def confirm_export(self, target_path: str) -> None:
        record = self._pending_export_record
        self._pending_export_record = None

        if record is None or not target_path:
            return

        try:
            current_record = self._container.history_api.get_record(
                str(record["id"])
            )

            if current_record is None:
                raise RuntimeError("Результат был удалён.")

            result = self._container.export_api.export_record(
                current_record,
                target_path,
            )

            if result["status"] != "ok":
                raise RuntimeError("Не удалось экспортировать модель.")

            self._view.show_message(
                f"Экспорт завершён: {result['path']}"
            )

        except Exception as exc:
            self._view.show_error(str(exc))

    def delete_result(self) -> None:
        if self._screen.is_running:
            return

        try:
            record = self._get_result_record()

            if record is None:
                return

            deleted = self._container.history_api.delete_record(
                str(record["id"])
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

    # ----------------------------------------
    # Навигация
    # ----------------------------------------

    def open_history(self) -> None:
        if self._screen.is_running:
            return

        self._screen.close_lightbox()
        self._render()

        self._navigate_to_history()