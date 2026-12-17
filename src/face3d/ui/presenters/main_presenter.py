from dataclasses import replace

from face3d.application.api.ui_state_api import UiStateApi
from face3d.application.dto.ui_state_dto import UiRoute

from face3d.ui.state.main_screen_store import MainScreenStore
from face3d.ui.state.navigation_store import NavigationStore, Route

from face3d.ui.view_interfaces.main_view_interface import (
    MainViewInterface,
)


class MainPresenter:

    def __init__(
        self,
        view: MainViewInterface,
        ui_state_api: UiStateApi,
        navigation_store: NavigationStore,
        screen_store: MainScreenStore,
    ) -> None:
        self._view = view
        self._ui_state_api = ui_state_api
        self._navigation = navigation_store
        self._screen = screen_store

    def initialize(self) -> None:
        try:
            state = self._ui_state_api.load_state()

            self._screen.set_photos(
                list(state.photo_urls)
            )

            self._screen.select_photo(
                state.selected_photo_index
            )

            try:
                self._navigation.navigate(
                    state.active_route.value
                )

            except ValueError:
                self._navigation.navigate(
                    Route.RECONSTRUCTION
                )

        except Exception as exc:
            self._view.show_error(
                f"Не удалось восстановить состояние: {exc}"
            )

        self._render()

    def _render(self) -> None:
        self._view.render(
            self._navigation.active_route.value
        )

    def navigate(self, route: Route | str) -> None:
        if self._screen.is_running:
            return

        try:
            self._navigation.navigate(route)

        except ValueError:
            self._view.show_error(
                f"Неизвестный экран: {route}"
            )
            return

        self._screen.close_lightbox()
        self._render()
        self.save_state()

    def open_history(self) -> None:
        self.navigate(Route.HISTORY)

    def open_reconstruction(self) -> None:
        self.navigate(Route.RECONSTRUCTION)

    def save_state(self) -> None:
        try:
            state = self._ui_state_api.load_state()

            updated_state = replace(
                state,
                active_route=UiRoute(
                    self._navigation.active_route.value
                ),
                photo_urls=tuple(
                    self._screen.photo_urls
                ),
                selected_photo_index=(
                    self._screen.selected_photo_index
                ),
            )

            self._ui_state_api.save_state(
                updated_state
            )

        except Exception as exc:
            self._view.show_error(
                f"Не удалось сохранить состояние: {exc}"
            )