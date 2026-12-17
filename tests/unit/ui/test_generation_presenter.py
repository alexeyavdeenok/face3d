from copy import deepcopy

from face3d.composition.bootstrap import build_mock_container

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
        self.export_record = deepcopy(record)


class SyncGenerationExecutor:
    """Синхронный executor для unit-тестов."""

    def __init__(self, api):
        self.api = api
        self.is_running = False
        self.calls = []

    def start(
        self,
        photos,
        settings,
        on_finished,
        on_error,
    ):
        self.is_running = True

        self.calls.append((
            deepcopy(photos),
            deepcopy(settings),
        ))

        try:
            result = self.api.start_generation(
                photos,
                settings,
            )

        except Exception as exc:
            self.is_running = False
            on_error(str(exc))

        else:
            self.is_running = False
            on_finished(result)

    def cancel(self):
        self.api.cancel_generation()


def create_presenter(force_error=False):
    """Создание изолированного окружения для теста."""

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
        container=container,
        executor=executor,
        screen_store=screen,
        settings_store=settings,
        navigate_to_history=lambda: navigation.append("history"),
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


# ==========================================
# Генерация
# ==========================================


def test_successful_generation():
    presenter, screen, *_ = create_presenter()

    presenter.add_photos(["file:///photo.jpg"])
    presenter.generate()

    assert screen.status == GenerationStatus.SUCCESS
    assert screen.result is not None


def test_generation_error():
    presenter, screen, *_ = create_presenter(
        force_error=True
    )

    presenter.add_photos(["file:///photo.jpg"])
    presenter.generate()

    assert screen.status == GenerationStatus.ERROR


def test_retry_uses_previous_parameters():
    presenter, screen, view, container, executor, _ = (
        create_presenter(force_error=True)
    )

    presenter.add_photos(["file:///photo.jpg"])
    presenter.generate()

    presenter.update_setting("strength", 20)
    presenter.retry_generation()

    assert len(executor.calls) == 2

    assert executor.calls[0] == executor.calls[1]


# ==========================================
# Работа с результатом
# ==========================================


def test_delete_result_preserves_photos():
    presenter, screen, *_ = create_presenter()

    presenter.add_photos(["file:///photo.jpg"])
    presenter.generate()

    presenter.delete_result()

    assert screen.status == GenerationStatus.IDLE
    assert screen.result is None
    assert len(screen.photo_urls) == 1


def test_view_result():
    presenter, screen, view, container, *_ = (
        create_presenter()
    )

    presenter.add_photos(["file:///photo.jpg"])
    presenter.generate()
    presenter.view_result()

    assert container.preview_api.last_opened_record is not None


def test_export_result():
    presenter, screen, view, container, *_ = (
        create_presenter()
    )

    presenter.add_photos(["file:///photo.jpg"])
    presenter.generate()

    presenter.export_result()

    assert view.export_record is not None

    presenter.confirm_export("/tmp/model.obj")

    assert container.export_api.exported[-1]["path"] == (
        "/tmp/model.obj"
    )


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
# Просмотр и кадрирование фотографии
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