from copy import deepcopy
from threading import Event

from face3d.domain.enums import JobStatus

from face3d.application.dto.generation_dto import (
    GenerationRequestDto,
)

from face3d.composition.bootstrap import build_mock_container

from face3d.ui.mocks.apis import (
    MockPreviewApi,
    MockExportApi,
)

from face3d.ui.presenters.generation_presenter import (
    GenerationPresenter,
)

from face3d.ui.state.main_screen_store import (
    MainScreenStore,
    GenerationStatus,
)

from face3d.ui.state.settings_store import SettingsStore


class FakeView:
    """Тестовое представление без Qt и QML."""

    def __init__(self):
        self.screen = None
        self.settings = None
        self.errors = []
        self.messages = []
        self.export_record = None

    def render(self, screen, settings):
        self.screen = deepcopy(screen)
        self.settings = deepcopy(settings)

    def show_error(self, message):
        self.errors.append(message)

    def show_message(self, message):
        self.messages.append(message)

    def request_export_path(self, record):
        self.export_record = record


class SyncGenerationExecutor:
    """Синхронный исполнитель для unit-тестов."""

    def __init__(self, api):
        self.api = api
        self.is_running = False
        self.calls: list[GenerationRequestDto] = []
        self.cancel_event = None

    def start(
        self,
        request,
        on_finished,
        on_error,
    ):
        if self.is_running:
            raise RuntimeError("Generation is already running")

        self.is_running = True
        self.cancel_event = Event()

        self.calls.append(request)

        try:
            result = self.api.start_generation(
                request,
                cancel=self.cancel_event,
            )

        except Exception as exc:
            self.is_running = False
            self.cancel_event = None

            on_error(str(exc))

        else:
            self.is_running = False
            self.cancel_event = None

            on_finished(result)

    def cancel(self):
        if self.cancel_event is not None:
            self.cancel_event.set()


def create_presenter(force_error=False):
    container = build_mock_container(
        force_error=force_error,
        generation_delay=0,
    )

    screen = MainScreenStore()
    settings = SettingsStore()
    view = FakeView()

    executor = SyncGenerationExecutor(
        container.generation_api
    )

    navigation = []

    presenter = GenerationPresenter(
        view=view,
        generation_api=container.generation_api,
        settings_api=container.settings_api,
        history_api=container.history_api,
        preview_api=container.preview_api,
        export_api=container.export_api,
        executor=executor,
        screen_store=screen,
        settings_store=settings,
        navigate_to_history=lambda: navigation.append(
            "history"
        ),
        save_state=lambda: None,
    )

    presenter.initialize()

    return (
        presenter,
        screen,
        view,
        container,
        executor,
        navigation,
    )


# ==========================================
# Фотографии
# ==========================================


def test_add_photos():
    presenter, screen, *_ = create_presenter()

    presenter.add_photos(["file:///photo.jpg"])

    assert screen.photo_urls == [
        "file:///photo.jpg"
    ]


def test_add_photos_without_duplicates():
    presenter, screen, *_ = create_presenter()

    presenter.add_photos([
        "file:///photo.jpg",
        "file:///photo.jpg",
    ])

    assert len(screen.photo_urls) == 1


def test_remove_photo():
    presenter, screen, *_ = create_presenter()

    presenter.add_photos([
        "file:///first.jpg",
        "file:///second.jpg",
    ])

    presenter.remove_photo(0)

    assert screen.photo_urls == [
        "file:///second.jpg"
    ]


# ==========================================
# Генерация
# ==========================================


def test_successful_generation():
    presenter, screen, *_ = create_presenter()

    presenter.add_photos(["file:///photo.jpg"])
    presenter.generate()

    assert screen.status == GenerationStatus.SUCCESS
    assert screen.result is not None
    assert screen.result.status == JobStatus.DONE
    assert screen.result.record_id is not None


def test_generation_error():
    presenter, screen, *_ = create_presenter(
        force_error=True
    )

    presenter.add_photos(["file:///photo.jpg"])
    presenter.generate()

    assert screen.status == GenerationStatus.ERROR
    assert screen.result is not None
    assert screen.result.status == JobStatus.FAILED

    assert screen.result.error_code == (
        "GENERATION_FAILED"
    )


def test_generation_without_photos():
    presenter, screen, _, _, executor, _ = (
        create_presenter()
    )

    presenter.generate()

    assert screen.status == GenerationStatus.IDLE
    assert not executor.calls


def test_generation_uses_typed_request():
    presenter, _, _, _, executor, _ = (
        create_presenter()
    )

    presenter.add_photos(["file:///photo.jpg"])
    presenter.generate()

    request = executor.calls[0]

    assert isinstance(
        request,
        GenerationRequestDto,
    )

    assert request.photo_urls == (
        "file:///photo.jpg",
    )

    assert {
        parameter.key
        for parameter in request.parameters
    } == {
        "mesh_stride",
        "max_depth_jump",
        "focal_length_px",
        "hfov_deg",
        "depth_range",
        "min_face_pixels",
        "brightness",
        "contrast",
        "gamma",
    }


def test_retry_uses_previous_parameters():
    presenter, _, _, _, executor, _ = (
        create_presenter(force_error=True)
    )

    presenter.add_photos(["file:///photo.jpg"])
    presenter.generate()

    presenter.update_setting("max_depth_jump", 0.02)
    presenter.retry_generation()

    assert len(executor.calls) == 2

    assert executor.calls[0] == executor.calls[1]


def test_generation_uses_updated_reconstruction_setting():
    presenter, _, _, _, executor, _ = (
        create_presenter()
    )

    presenter.update_setting("hfov_deg", 90)

    presenter.add_photos(["file:///photo.jpg"])
    presenter.generate()

    parameters = {
        parameter.key: parameter.value
        for parameter in executor.calls[0].parameters
    }

    assert parameters["hfov_deg"] == 90


def test_invalid_setting_reports_error():
    presenter, _, view, _, _, _ = (
        create_presenter()
    )

    presenter.update_setting("max_depth_jump", "invalid")

    assert view.errors


# ==========================================
# Работа с результатом
# ==========================================


def test_delete_result_preserves_photos():
    presenter, screen, _, container, _, _ = (
        create_presenter()
    )

    presenter.add_photos(["file:///photo.jpg"])
    presenter.generate()

    assert screen.result is not None

    record_id = screen.result.record_id

    assert record_id is not None

    presenter.delete_result()

    assert screen.status == GenerationStatus.IDLE
    assert screen.result is None
    assert len(screen.photo_urls) == 1

    assert container.history_api.get_record(
        record_id
    ) is None


def test_view_result():
    presenter, screen, _, container, _, _ = (
        create_presenter()
    )

    presenter.add_photos(["file:///photo.jpg"])
    presenter.generate()
    presenter.view_result()

    preview_api = container.preview_api

    assert isinstance(
        preview_api,
        MockPreviewApi,
    )

    record = preview_api.last_opened_record

    assert record is not None
    assert screen.result is not None

    assert record.id == screen.result.record_id


def test_export_result(tmp_path):
    presenter, _, view, container, _, _ = (
        create_presenter()
    )

    presenter.add_photos(["file:///photo.jpg"])
    presenter.generate()

    presenter.export_result()

    assert view.export_record is not None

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


def test_cancel_export():
    presenter, _, _, container, _, _ = (
        create_presenter()
    )

    presenter.add_photos(["file:///photo.jpg"])
    presenter.generate()

    presenter.export_result()
    presenter.cancel_export()

    presenter.confirm_export("model.obj")

    export_api = container.export_api

    assert isinstance(
        export_api,
        MockExportApi,
    )

    assert not export_api.exported


# ==========================================
# Навигация
# ==========================================


def test_open_history():
    presenter, _, _, _, _, navigation = (
        create_presenter()
    )

    presenter.open_history()

    assert navigation == ["history"]


# ==========================================
# Lightbox
# ==========================================


def test_lightbox():
    presenter, screen, *_ = create_presenter()

    presenter.add_photos(["file:///photo.jpg"])
    presenter.open_photo(0)

    assert screen.lightbox_open

    presenter.start_crop()

    assert screen.crop_mode

    presenter.cancel_crop()

    assert not screen.crop_mode

    presenter.close_photo()

    assert not screen.lightbox_open