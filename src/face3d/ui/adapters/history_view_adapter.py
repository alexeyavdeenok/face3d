from copy import deepcopy
from PySide6.QtCore import QObject, Property, Signal, Slot, QUrl

class HistoryViewAdapter(QObject):
    stateChanged = Signal()
    errorOccurred = Signal(str)
    messageOccurred = Signal(str)
    exportPathRequested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._presenter = None
        self._state = dict(rows=[], options={}, filters={}, selectedIndex=-1, record=None)

    def bind_presenter(self, presenter):
        self._presenter = presenter

    @Property('QVariantMap', notify=stateChanged)
    def state(self):
        return deepcopy(self._state)

    def update_state(self, state):
        if state != self._state:
            self._state = deepcopy(state)
            self.stateChanged.emit()

    @Slot()
    def refresh(self):
        self._presenter.refresh()

    @Slot('QVariantMap')
    def setFilters(self, filters):
        self._presenter.set_filters(filters)

    @Slot(int)
    def select(self, index):
        self._presenter.select(index)

    @Slot()
    def viewResult(self):
        self._presenter.view_result()

    @Slot()
    def exportResult(self):
        self._presenter.export_result()

    @Slot(QUrl)
    def confirmExport(self, url):
        if url.isLocalFile():
            self._presenter.confirm_export(url.toLocalFile())
        else:
            self._presenter.cancel_export()
            self.errorOccurred.emit('Выберите локальный файл')

    @Slot()
    def cancelExport(self):
        self._presenter.cancel_export()

    @Slot(str)
    def deleteResult(self, record_id):
        self._presenter.delete_result(record_id)
