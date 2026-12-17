class HistoryView:
    def __init__(self, adapter):
        self.adapter = adapter

    def render(self, store):
        self.adapter.update_state(dict(rows=store.rows, options=store.options,
            filters=store.filters, selectedIndex=store.selected_index,
            record=store.selected_record))

    def show_error(self, message):
        self.adapter.errorOccurred.emit(message)

    def show_message(self, message):
        self.adapter.messageOccurred.emit(message)

    def request_export_path(self):
        self.adapter.exportPathRequested.emit()
