from dataclasses import dataclass
from enum import Enum


class Route(str, Enum):
    RECONSTRUCTION = "reconstruction"
    HISTORY = "history"


@dataclass
class NavigationStore:
    active_route: Route = Route.RECONSTRUCTION

    def navigate(self, route: Route | str) -> None:
        self.active_route = Route(route)