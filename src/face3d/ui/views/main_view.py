from face3d.ui.adapters.main_view_adapter import MainViewAdapter


class MainView:

    def __init__(
        self,
        adapter: MainViewAdapter,
    ) -> None:

        self._adapter = adapter

    def render(self, active_route: str) -> None:
        self._adapter.set_active_route(active_route)

    def show_error(self, message: str) -> None:
        self._adapter.errorOccurred.emit(message)