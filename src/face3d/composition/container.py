from dataclasses import dataclass

from face3d.application.api.generation_api import GenerationApi
from face3d.application.api.settings_api import SettingsApi
from face3d.application.api.history_api import HistoryApi
from face3d.application.api.preview_api import PreviewApi
from face3d.application.api.export_api import ExportApi
from face3d.application.api.ui_state_api import UiStateApi


@dataclass(frozen=True)
class Container:
    generation_api: GenerationApi
    settings_api: SettingsApi
    history_api: HistoryApi
    preview_api: PreviewApi
    export_api: ExportApi
    ui_state_api: UiStateApi