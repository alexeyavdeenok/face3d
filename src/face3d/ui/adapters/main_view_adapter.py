from __future__ import annotations

from typing import TYPE_CHECKING

from PySide6.QtCore import QObject, Property, Signal, Slot

if TYPE_CHECKING:
    from face3d.ui.presenters.main_presenter import MainPresenter


class MainViewAdapter(QObject):

    activeRouteChanged = Signal()
    errorOccurred = Signal(str)

    def __init__(
        self,
        parent: QObject | None = None,
    ) -> None:

        super().__init__(parent)

        self._active_route = "reconstruction"
        self._presenter: MainPresenter | None = None

    def bind_presenter(
        self,
        presenter: MainPresenter,
    ) -> None:

        self._presenter = presenter

    @Property(str, notify=activeRouteChanged)
    def activeRoute(self) -> str:
        return self._active_route

    def set_active_route(self, route: str) -> None:
        if self._active_route == route:
            return

        self._active_route = route
        self.activeRouteChanged.emit()

    @Slot()
    def openHistory(self) -> None:
        if self._presenter:
            self._presenter.open_history()

    @Slot()
    def openReconstruction(self) -> None:
        if self._presenter:
            self._presenter.open_reconstruction()

    @Slot(str)
    def navigate(self, route: str) -> None:
        if self._presenter:
            self._presenter.navigate(route)

    @Slot()
    def saveState(self) -> None:
        if self._presenter:
            self._presenter.save_state()