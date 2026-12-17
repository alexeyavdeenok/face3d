from __future__ import annotations

from typing import Any

from face3d.domain.enums import JobStatus

from face3d.application.api.history_api import HistoryApi
from face3d.application.api.preview_api import PreviewApi
from face3d.application.api.export_api import ExportApi

from face3d.application.dto.history_dto import (
    HistoryRecordDto,
    HistoryFiltersDto,
)

from face3d.application.dto.export_dto import ExportStatus

from face3d.ui.mappers.history_mapper import (
    history_filters_from_qml,
    normalize_history_filters,
)

from face3d.ui.state.history_screen_store import (
    HistoryScreenStore,
)

from face3d.ui.view_interfaces.history_view_interface import (
    HistoryViewInterface,
)


class HistoryPresenter:

    def __init__(
        self,
        view: HistoryViewInterface,
        history_api: HistoryApi,
        preview_api: PreviewApi,
        export_api: ExportApi,
        store: HistoryScreenStore,
    ) -> None:

        self.view = view
        self.store = store

        self._history_api = history_api
        self._preview_api = preview_api
        self._export_api = export_api

        self.pending_export_id: str | None = None

    # ==========================================
    # Загрузка истории
    # ==========================================

    def refresh(self) -> None:
        self._refresh(self.store.filters)

    def _refresh(
        self,
        filters: HistoryFiltersDto,
    ) -> None:

        try:
            options = self._history_api.get_filter_options()

            normalized_filters = normalize_history_filters(
                filters,
                options,
            )

            records = self._history_api.list_records(
                normalized_filters
            )

            self.store.options = options
            self.store.filters = normalized_filters
            self.store.rows = list(records)

            if self.store.selected_index < 0:
                self.store.selected_id = None

            self.view.render(self.store)

        except Exception as exc:
            self.view.show_error(str(exc))

    # ==========================================
    # Фильтрация
    # ==========================================

    def set_filters(
        self,
        filters: dict[str, Any],
    ) -> None:

        try:
            parsed_filters = history_filters_from_qml(
                filters
            )

        except Exception as exc:
            self.view.show_error(str(exc))
            self.view.render(self.store)
            return

        self._refresh(parsed_filters)

    # ==========================================
    # Выбор записи
    # ==========================================

    def select(self, index: int) -> None:
        if 0 <= index < len(self.store.rows):
            self.store.selected_id = (
                self.store.rows[index].id
            )

        else:
            self.store.selected_id = None

        self.view.render(self.store)

    def _record(
        self,
        successful: bool = False,
    ) -> HistoryRecordDto | None:

        if self.store.selected_id is None:
            return None

        record = self._history_api.get_record(
            self.store.selected_id
        )

        if record is None:
            raise ValueError(
                "Запись не найдена"
            )

        if successful and record.status != JobStatus.DONE:
            raise ValueError(
                "Реконструкция не завершена успешно"
            )

        return record

    # ==========================================
    # Просмотр результата
    # ==========================================

    def view_result(self) -> None:
        try:
            record = self._record(
                successful=True
            )

            if record is not None:
                self._preview_api.open_record_preview(
                    record
                )

        except Exception as exc:
            self.view.show_error(str(exc))

    # ==========================================
    # Экспорт
    # ==========================================

    def export_result(self) -> None:
        self.pending_export_id = None

        try:
            record = self._record(
                successful=True
            )

            if record is None:
                return

            self.pending_export_id = record.id

            self.view.request_export_path()

        except Exception as exc:
            self.pending_export_id = None
            self.view.show_error(str(exc))

    def cancel_export(self) -> None:
        self.pending_export_id = None

    def confirm_export(
        self,
        path: str,
    ) -> None:

        record_id = self.pending_export_id

        self.cancel_export()

        if not record_id or not path:
            return

        try:
            record = self._history_api.get_record(
                record_id
            )

            if record is None:
                raise ValueError(
                    "Результат недоступен"
                )

            if record.status != JobStatus.DONE:
                raise ValueError(
                    "Реконструкция не завершена успешно"
                )

            result = self._export_api.export_record(
                record,
                path,
            )

            if result.status == ExportStatus.CANCELLED:
                return

            if (
                result.status != ExportStatus.SUCCESS
                or not result.path
            ):
                raise ValueError(
                    result.info_text
                    or "Ошибка экспорта"
                )

            self.view.show_message(
                f"Экспорт завершён: {result.path}"
            )

        except Exception as exc:
            self.view.show_error(str(exc))

    # ==========================================
    # Удаление результата
    # ==========================================

    def delete_result(
        self,
        record_id: str,
    ) -> None:

        record_id = str(record_id)

        try:
            deleted = self._history_api.delete_record(
                record_id
            )

            if not deleted:
                raise ValueError(
                    "Запись не найдена"
                )

            if self.store.selected_id == record_id:
                self.store.selected_id = None

            if self.pending_export_id == record_id:
                self.pending_export_id = None

            self.refresh()

        except Exception as exc:
            self.view.show_error(str(exc))