from face3d.application.dto.ui_state_dto import (
    UiStateDto,
    UiRoute,
)

from face3d.composition.bootstrap import (
    build_mock_container,
)

from face3d.ui.presenters.main_presenter import (
    MainPresenter,
)

from face3d.ui.state.main_screen_store import (
    MainScreenStore,
)

from face3d.ui.state.navigation_store import (
    NavigationStore,
    Route,
)


class FakeMainView:

    def __init__(self):
        self.active_route = None
        self.errors = []

    def render(self, active_route):
        self.active_route = active_route

    def show_error(self, message):
        self.errors.append(message)


def create_presenter(initial_state=None):
    container = build_mock_container(
        generation_delay=0,
    )

    if initial_state is not None:
        container.ui_state_api.save_state(
            initial_state
        )

    view = FakeMainView()
    navigation = NavigationStore()
    screen = MainScreenStore()

    presenter = MainPresenter(
        view=view,
        ui_state_api=container.ui_state_api,
        navigation_store=navigation,
        screen_store=screen,
    )

    presenter.initialize()

    return (
        presenter,
        view,
        navigation,
        screen,
        container,
    )


def test_initial_route():
    _, view, navigation, _, _ = create_presenter()

    assert navigation.active_route == (
        Route.RECONSTRUCTION
    )

    assert view.active_route == "reconstruction"


def test_open_history():
    presenter, view, navigation, _, _ = (
        create_presenter()
    )

    presenter.open_history()

    assert navigation.active_route == Route.HISTORY
    assert view.active_route == "history"


def test_return_to_reconstruction():
    presenter, view, navigation, _, _ = (
        create_presenter()
    )

    presenter.open_history()
    presenter.open_reconstruction()

    assert navigation.active_route == (
        Route.RECONSTRUCTION
    )

    assert view.active_route == "reconstruction"


def test_navigation_preserves_photos():
    presenter, _, _, screen, _ = create_presenter()

    screen.set_photos([
        "file:///photo.jpg",
    ])

    presenter.open_history()
    presenter.open_reconstruction()

    assert screen.photo_urls == [
        "file:///photo.jpg",
    ]


def test_navigation_blocked_during_generation():
    presenter, _, navigation, screen, _ = (
        create_presenter()
    )

    screen.set_photos(["file:///photo.jpg"])
    screen.begin_generation()

    presenter.open_history()

    assert navigation.active_route == (
        Route.RECONSTRUCTION
    )


def test_save_state():
    presenter, _, _, screen, container = (
        create_presenter()
    )

    screen.set_photos([
        "file:///first.jpg",
        "file:///second.jpg",
    ])

    screen.select_photo(1)

    presenter.open_history()
    presenter.save_state()

    state = container.ui_state_api.load_state()

    assert isinstance(state, UiStateDto)

    assert state.active_route == UiRoute.HISTORY

    assert state.photo_urls == (
        "file:///first.jpg",
        "file:///second.jpg",
    )

    assert state.selected_photo_index == 1


def test_restore_state():
    initial_state = UiStateDto(
        active_route=UiRoute.HISTORY,
        photo_urls=(
            "file:///first.jpg",
            "file:///second.jpg",
        ),
        selected_photo_index=1,
    )

    _, view, navigation, screen, _ = (
        create_presenter(initial_state)
    )

    assert navigation.active_route == Route.HISTORY
    assert view.active_route == "history"

    assert screen.photo_urls == [
        "file:///first.jpg",
        "file:///second.jpg",
    ]

    assert screen.selected_photo_index == 1


def test_invalid_route():
    presenter, view, navigation, _, _ = (
        create_presenter()
    )

    presenter.navigate("unknown")

    assert view.errors

    assert navigation.active_route == (
        Route.RECONSTRUCTION
    )