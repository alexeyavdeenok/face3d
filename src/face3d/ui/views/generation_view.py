from typing import Any

from face3d.ui.adapters.generation_view_adapter import (
    GenerationViewAdapter,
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

        result = screen.result or {}

        self._adapter.update_state({
            "photos": list(screen.photo_urls),

            "settings": settings.snapshot(),

            "selectedPhotoIndex": (
                screen.selected_photo_index
            ),

            "selectedPhotoUrl": (
                screen.selected_photo or ""
            ),

            "status": screen.status.value,

            "infoText": result.get("info_text") or "",

            "recordId": result.get("record_id") or "",

            "previewUrl": result.get("preview_url") or "",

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

    def show_error(self, message: str) -> None:
        self._adapter.errorOccurred.emit(message)

    def show_message(self, message: str) -> None:
        self._adapter.messageOccurred.emit(message)

    def request_export_path(
        self,
        record: dict[str, Any],
    ) -> None:

        self._adapter.exportPathRequested.emit(record)