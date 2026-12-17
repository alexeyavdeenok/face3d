from face3d.application.dto.history_dto import HistoryRecordDto

from face3d.ui.adapters.generation_view_adapter import (
    GenerationViewAdapter,
)

from face3d.ui.mappers.history_mapper import (
    history_record_to_qml,
)

from face3d.ui.mappers.settings_mapper import (
    settings_to_qml,
)

from face3d.ui.state.main_screen_store import (
    MainScreenStore,
    GenerationStatus,
)

from face3d.ui.state.settings_store import SettingsStore


class GenerationView:

    def __init__(
        self,
        adapter: GenerationViewAdapter,
    ) -> None:

        self._adapter = adapter

    def render(
        self,
        screen: MainScreenStore,
        settings: SettingsStore,
    ) -> None:

        result = screen.result

        self._adapter.update_state({
            "photos": list(
                screen.photo_urls
            ),

            "settings": settings_to_qml(
                settings.snapshot()
            ),

            "selectedPhotoIndex": (
                screen.selected_photo_index
            ),

            "selectedPhotoUrl": (
                screen.selected_photo or ""
            ),

            "status": screen.status.value,

            "infoText": (
                result.info_text
                if result is not None
                else ""
            ),

            "recordId": (
                result.record_id or ""
                if result is not None
                else ""
            ),

            "previewUrl": (
                result.preview_url or ""
                if result is not None
                else ""
            ),

            "lightboxOpen": screen.lightbox_open,

            "cropMode": screen.crop_mode,

            "isRunning": screen.is_running,

            "hasPhotos": screen.has_photos,

            "canGenerate": screen.can_generate,

            "hasResult": screen.status in (
                GenerationStatus.SUCCESS,
                GenerationStatus.ERROR,
            ),
        })

    def show_error(
        self,
        message: str,
    ) -> None:

        self._adapter.errorOccurred.emit(
            message
        )

    def show_message(
        self,
        message: str,
    ) -> None:

        self._adapter.messageOccurred.emit(
            message
        )

    def request_export_path(
        self,
        record: HistoryRecordDto,
    ) -> None:

        self._adapter.exportPathRequested.emit(
            history_record_to_qml(record)
        )