from face3d.ui.adapters.history_view_adapter import (
    HistoryViewAdapter,
)

from face3d.ui.state.history_screen_store import (
    HistoryScreenStore,
)

from face3d.ui.mappers.history_mapper import (
    history_record_to_qml,
    history_records_to_qml,
    history_options_to_qml,
    history_filters_to_qml,
)


class HistoryView:

    def __init__(
        self,
        adapter: HistoryViewAdapter,
    ) -> None:

        self.adapter = adapter

    def render(
        self,
        store: HistoryScreenStore,
    ) -> None:

        selected_record = store.selected_record

        self.adapter.update_state({
            "rows": history_records_to_qml(
                store.rows
            ),

            "options": history_options_to_qml(
                store.options
            ),

            "filters": history_filters_to_qml(
                store.filters
            ),

            "selectedIndex": store.selected_index,

            "record": (
                history_record_to_qml(selected_record)
                if selected_record is not None
                else None
            ),
        })

    def show_error(
        self,
        message: str,
    ) -> None:

        self.adapter.errorOccurred.emit(
            message
        )

    def show_message(
        self,
        message: str,
    ) -> None:

        self.adapter.messageOccurred.emit(
            message
        )

    def request_export_path(self) -> None:
        self.adapter.exportPathRequested.emit()