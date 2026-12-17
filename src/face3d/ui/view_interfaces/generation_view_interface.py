from typing import Protocol

from face3d.application.dto.history_dto import HistoryRecordDto

from face3d.ui.state.main_screen_store import MainScreenStore
from face3d.ui.state.settings_store import SettingsStore


class GenerationViewInterface(Protocol):

    def render(
        self,
        screen: MainScreenStore,
        settings: SettingsStore,
    ) -> None:
        """Обновить состояние представления."""
        ...

    def show_error(
        self,
        message: str,
    ) -> None:
        """Показать сообщение об ошибке."""
        ...

    def show_message(
        self,
        message: str,
    ) -> None:
        """Показать информационное сообщение."""
        ...

    def request_export_path(
        self,
        record: HistoryRecordDto,
    ) -> None:
        """Открыть диалог выбора пути экспорта."""
        ...