from typing import Protocol


class MainViewInterface(Protocol):

    def render(self, active_route: str) -> None:
        ...

    def show_error(self, message: str) -> None:
        ...