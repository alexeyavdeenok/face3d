from copy import deepcopy
from face3d.ui.state.history_screen_store import HistoryScreenStore

class HistoryPresenter:
    def __init__(self, view, container, store: HistoryScreenStore):
        self.view = view
        self.container = container
        self.store = store
        self.pending_export_id = None

    def refresh(self):
        try:
            self.store.options = self.container.history_api.get_filter_options()
            for key, values in self.store.options.items():
                if self.store.filters.get(key) not in values:
                    self.store.filters[key] = values[0] if values else ''
            self.store.rows = self.container.history_api.list_records(self.store.filters)
            if self.store.selected_index < 0:
                self.store.selected_id = None
            self.view.render(self.store)
        except Exception as exc:
            self.view.show_error(str(exc))

    def set_filters(self, filters):
        self.store.filters = {k: str(v) for k, v in filters.items()
                              if k in ('status', 'date', 'sort')}
        self.refresh()

    def select(self, index):
        self.store.selected_id = (str(self.store.rows[index]['id'])
                                  if 0 <= index < len(self.store.rows) else None)
        self.view.render(self.store)

    def _record(self, successful=False):
        if self.store.selected_id is None:
            return None
        record = self.container.history_api.get_record(self.store.selected_id)
        if not record:
            raise ValueError('Запись не найдена')
        if successful and record.get('status') != 'Выполнено':
            raise ValueError('Реконструкция не завершена успешно')
        return record

    def view_result(self):
        try:
            record = self._record(True)
            if record:
                self.container.preview_api.open_record_preview(record)
        except Exception as exc:
            self.view.show_error(str(exc))

    def export_result(self):
        try:
            record = self._record(True)
            if record:
                self.pending_export_id = str(record['id'])
                self.view.request_export_path()
        except Exception as exc:
            self.view.show_error(str(exc))

    def cancel_export(self):
        self.pending_export_id = None

    def confirm_export(self, path):
        record_id = self.pending_export_id
        self.cancel_export()
        if not record_id or not path:
            return
        try:
            record = self.container.history_api.get_record(record_id)
            if not record or record.get('status') != 'Выполнено':
                raise ValueError('Результат недоступен')
            result = self.container.export_api.export_record(record, path)
            if result.get('status') != 'ok':
                raise ValueError('Ошибка экспорта')
            self.view.show_message('Экспорт завершён: ' + str(result['path']))
        except Exception as exc:
            self.view.show_error(str(exc))

    def delete_result(self, record_id):
        try:
            if not self.container.history_api.delete_record(str(record_id)):
                raise ValueError('Запись не найдена')
            if self.store.selected_id == str(record_id):
                self.store.selected_id = None
            self.refresh()
        except Exception as exc:
            self.view.show_error(str(exc))
