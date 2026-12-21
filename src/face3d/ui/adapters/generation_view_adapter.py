from __future__ import annotations

from copy import deepcopy
from typing import TYPE_CHECKING, Any

from PySide6.QtCore import (
    QObject,
    Property,
    Signal,
    Slot,
    QUrl,
)

if TYPE_CHECKING:
    from face3d.ui.presenters.generation_presenter import (
        GenerationPresenter,
    )


class GenerationViewAdapter(QObject):

    stateChanged = Signal()

    errorOccurred = Signal(str)
    messageOccurred = Signal(str)

    exportPathRequested = Signal("QVariantMap")

    def __init__(
        self,
        parent: QObject | None = None,
    ) -> None:

        super().__init__(parent)

        self._presenter: GenerationPresenter | None = None

        self._state: dict[str, Any] = {
            "photos": [],
            "settings": [],
            "selectedPhotoIndex": -1,
            "selectedPhotoUrl": "",
            "status": "idle",
            "infoText": "",
            "recordId": "",
            "previewUrl": "",
            "lightboxOpen": False,
            "cropMode": False,
            "isRunning": False,
            "hasPhotos": False,
            "canGenerate": False,
            "hasResult": False,
        }

    def bind_presenter(
        self,
        presenter: GenerationPresenter,
    ) -> None:

        self._presenter = presenter

    @Property("QVariantMap", notify=stateChanged)
    def state(self) -> dict[str, Any]:
        return deepcopy(self._state)

    def update_state(
        self,
        state: dict[str, Any],
    ) -> None:

        if self._state == state:
            return

        self._state = deepcopy(state)
        self.stateChanged.emit()

    # ----------------------------------------
    # Фотографии
    # ----------------------------------------

    @Slot("QVariantList")
    def addPhotos(self, sources: list) -> None:
        if self._presenter is None:
            return

        urls = [
            source.toString()
            if isinstance(source, QUrl)
            else str(source)
            for source in sources
        ]

        self._presenter.add_photos(urls)

    @Slot(int)
    def removePhoto(self, index: int) -> None:
        if self._presenter:
            self._presenter.remove_photo(index)

    @Slot(int)
    def selectPhoto(self, index: int) -> None:
        if self._presenter:
            self._presenter.select_photo(index)

    @Slot(int)
    def openPhoto(self, index: int) -> None:
        if self._presenter:
            self._presenter.open_photo(index)

    @Slot()
    def closePhoto(self) -> None:
        if self._presenter:
            self._presenter.close_photo()

    @Slot()
    def removeSelectedPhoto(self) -> None:
        if self._presenter:
            self._presenter.remove_selected_photo()

    # ----------------------------------------
    # Кадрирование
    # ----------------------------------------

    @Slot()
    def startCrop(self) -> None:
        if self._presenter:
            self._presenter.start_crop()

    @Slot()
    def cancelCrop(self) -> None:
        if self._presenter:
            self._presenter.cancel_crop()

    @Slot("QVariantMap")
    def confirmCrop(self, crop_rect: dict) -> None:
        if self._presenter:
            self._presenter.confirm_crop(crop_rect)

    # ----------------------------------------
    # Настройки
    # ----------------------------------------

    @Slot(str, "QVariant")
    def updateSetting(self, key: str, value: Any) -> None:
        if self._presenter:
            self._presenter.update_setting(key, value)

    @Slot()
    def resetSettings(self) -> None:
        if self._presenter:
            self._presenter.reset_settings()

    # ----------------------------------------
    # Генерация
    # ----------------------------------------

    @Slot()
    def generate(self) -> None:
        if self._presenter:
            self._presenter.generate()

    @Slot()
    def retryGeneration(self) -> None:
        if self._presenter:
            self._presenter.retry_generation()

    @Slot()
    def cancelGeneration(self) -> None:
        if self._presenter:
            self._presenter.cancel_generation()

    # ----------------------------------------
    # Результат
    # ----------------------------------------

    @Slot()
    def resetReconstruction(self) -> None:
        if self._presenter:
            self._presenter.reset_reconstruction()

    @Slot()
    def viewResult(self) -> None:
        if self._presenter:
            self._presenter.view_result()

    @Slot()
    def exportResult(self) -> None:
        if self._presenter:
            self._presenter.export_result()

    @Slot(QUrl)
    def confirmExport(self, target: QUrl) -> None:
        if self._presenter is None:
            return

        if not target.isLocalFile():
            self.errorOccurred.emit(
                "Необходимо выбрать локальный файл."
            )
            self._presenter.cancel_export()
            return

        self._presenter.confirm_export(
            target.toLocalFile()
        )

    @Slot()
    def cancelExport(self) -> None:
        if self._presenter:
            self._presenter.cancel_export()

    @Slot()
    def deleteResult(self) -> None:
        if self._presenter:
            self._presenter.delete_result()

    @Slot()
    def openHistory(self) -> None:
        if self._presenter:
            self._presenter.open_history()