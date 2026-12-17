from copy import deepcopy

from face3d.domain.enums import JobStatus

from face3d.application.dto.history_dto import (
    HistorySort,
)

from face3d.composition.bootstrap import (
    build_mock_container,
)

from face3d.ui.mocks.apis import (
    MockPreviewApi,
    MockExportApi,
)

from face3d.ui.presenters.history_presenter import (
    HistoryPresenter,
)

from face3d.ui.state.history_screen_store import (
    HistoryScreenStore,
)


class FakeHistoryView:

    def __init__(self):
        self.store = None
        self.errors = []
        self.messages = []
        self.export_requested = False

    def render(self, store):
        self.store = deepcopy(store)

    def show_error(self, message):
        self.errors.append(message)

    def show_message(self, message):
        self.messages.append(message)

    def request_export_path(self):
        self.export_requested = True


def create_presenter():
    container = build_mock_container(
        seed_history=True,
        generation_delay=0,
    )

    store = HistoryScreenStore()
    view = FakeHistoryView()

    presenter = HistoryPresenter(
        view=view,
        history_api=container.history_api,
        preview_api=container.preview_api,
        export_api=container.export_api,
        store=store,
    )

    presenter.refresh()

    return presenter, store, view, container


def test_refresh_history():
    _, store, view, _ = create_presenter()

    assert len(store.rows) == 6
    assert view.store is not None
    assert not view.errors


def test_select_record():
    presenter, store, _, _ = create_presenter()

    presenter.select(0)

    assert store.selected_index == 0
    assert store.selected_record is not None

    assert store.selected_id == store.rows[0].id


def test_clear_selection():
    presenter, store, _, _ = create_presenter()

    presenter.select(0)
    presenter.select(-1)

    assert store.selected_index == -1
    assert store.selected_record is None
    assert store.selected_id is None


def test_filter_successful_records():
    presenter, store, _, _ = create_presenter()

    presenter.set_filters({
        "status": "Выполнено",
        "date": "Все даты",
        "sort": "Сначала новые",
    })

    assert store.filters.status == JobStatus.DONE
    assert len(store.rows) == 4

    assert all(
        record.status == JobStatus.DONE
        for record in store.rows
    )


def test_filter_failed_records():
    presenter, store, _, _ = create_presenter()

    presenter.set_filters({
        "status": "Ошибка",
        "date": "Все даты",
        "sort": "Сначала новые",
    })

    assert len(store.rows) == 2

    assert all(
        record.status == JobStatus.FAILED
        for record in store.rows
    )


def test_filter_by_date():
    presenter, store, _, _ = create_presenter()

    presenter.set_filters({
        "status": "Все",
        "date": "17.12.2026",
        "sort": "Сначала новые",
    })

    assert len(store.rows) == 2

    assert all(
        record.created_at.astimezone().day == 17
        for record in store.rows
    )


def test_sort_by_duration():
    presenter, store, _, _ = create_presenter()

    presenter.set_filters({
        "status": "Все",
        "date": "Все даты",
        "sort": "По длительности",
    })

    durations = [
        record.duration_seconds
        for record in store.rows
    ]

    assert store.filters.sort == HistorySort.DURATION

    assert durations == sorted(durations)


def test_invalid_filter_reports_error():
    presenter, store, view, _ = create_presenter()

    previous_filters = store.filters

    presenter.set_filters({
        "status": "unknown",
    })

    assert view.errors
    assert store.filters == previous_filters


def test_view_successful_record():
    presenter, store, _, container = create_presenter()

    index = next(
        index
        for index, record in enumerate(store.rows)
        if record.status == JobStatus.DONE
    )

    presenter.select(index)
    presenter.view_result()

    preview_api = container.preview_api

    assert isinstance(
        preview_api,
        MockPreviewApi,
    )

    assert preview_api.last_opened_record == (
        store.selected_record
    )


def test_cannot_view_failed_record():
    presenter, store, view, container = (
        create_presenter()
    )

    index = next(
        index
        for index, record in enumerate(store.rows)
        if record.status == JobStatus.FAILED
    )

    presenter.select(index)
    presenter.view_result()

    preview_api = container.preview_api

    assert isinstance(
        preview_api,
        MockPreviewApi,
    )

    assert preview_api.last_opened_record is None
    assert view.errors


def test_export_record(tmp_path):
    presenter, store, view, container = (
        create_presenter()
    )

    index = next(
        index
        for index, record in enumerate(store.rows)
        if record.status == JobStatus.DONE
    )

    presenter.select(index)
    presenter.export_result()

    assert view.export_requested

    target = str(tmp_path / "model.obj")

    presenter.confirm_export(target)

    export_api = container.export_api

    assert isinstance(
        export_api,
        MockExportApi,
    )

    assert export_api.exported[-1].path == target
    assert view.messages
    assert not view.errors


def test_delete_record():
    presenter, store, _, container = create_presenter()

    presenter.select(0)

    record_id = store.selected_id

    assert record_id is not None

    presenter.delete_result(record_id)

    assert len(store.rows) == 5
    assert store.selected_id is None

    assert container.history_api.get_record(
        record_id
    ) is None


def test_delete_missing_record():
    presenter, store, view, _ = create_presenter()

    presenter.delete_result("missing")

    assert len(store.rows) == 6
    assert view.errors


def test_filter_reset_after_deleting_all_matching_records():
    presenter, store, _, _ = create_presenter()

    presenter.set_filters({
        "status": "Ошибка",
        "date": "Все даты",
        "sort": "Сначала новые",
    })

    record_ids = [
        record.id
        for record in store.rows
    ]

    for record_id in record_ids:
        presenter.delete_result(record_id)

    assert store.filters.status is None
    assert len(store.rows) == 4