import sys
from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine

from face3d.composition.bootstrap import build_mock_container

from face3d.ui.adapters.main_view_adapter import MainViewAdapter
from face3d.ui.adapters.generation_view_adapter import (
    GenerationViewAdapter,
)

from face3d.ui.views.main_view import MainView
from face3d.ui.views.generation_view import GenerationView

from face3d.ui.presenters.main_presenter import MainPresenter
from face3d.ui.presenters.generation_presenter import (
    GenerationPresenter,
)

from face3d.ui.state.main_screen_store import MainScreenStore
from face3d.ui.state.navigation_store import NavigationStore
from face3d.ui.state.settings_store import SettingsStore

from face3d.ui.workers.qt_generation_executor import (
    QtGenerationExecutor,
)


def main() -> int:

    app = QGuiApplication(sys.argv)

    app.setApplicationName("Face3D")
    app.setOrganizationName("Face3D")

    engine = QQmlApplicationEngine()

    # Application API

    container = build_mock_container(
        force_error=False,
        generation_delay=3.0,
    )

    # Stores

    screen_store = MainScreenStore()
    settings_store = SettingsStore()
    navigation_store = NavigationStore()

    # Adapters

    main_adapter = MainViewAdapter()
    generation_adapter = GenerationViewAdapter()

    # Views

    main_view = MainView(main_adapter)
    generation_view = GenerationView(generation_adapter)

    # Executor

    executor = QtGenerationExecutor(
        container.generation_api
    )

    # Presenters

    main_presenter = MainPresenter(
        view=main_view,
        ui_state_api=container.ui_state_api,
        navigation_store=navigation_store,
        screen_store=screen_store,
    )

    generation_presenter = GenerationPresenter(
        view=generation_view,
        container=container,
        executor=executor,
        screen_store=screen_store,
        settings_store=settings_store,
        navigate_to_history=main_presenter.open_history,
        save_state=main_presenter.save_state,
    )

    # Bindings

    main_adapter.bind_presenter(main_presenter)

    generation_adapter.bind_presenter(
        generation_presenter
    )

    # QML

    qml_dir = (
        Path(__file__).resolve().parent
        / "ui"
        / "qml"
    )

    engine.addImportPath(str(qml_dir))

    engine.setInitialProperties({
        "mainAdapter": main_adapter,
        "generationAdapter": generation_adapter,
    })

    main_qml = qml_dir / "Main.qml"

    engine.load(
        QUrl.fromLocalFile(str(main_qml))
    )

    if not engine.rootObjects():
        return 1

    # Initialize after QML has connected its signals.

    main_presenter.initialize()
    generation_presenter.initialize()

    app.aboutToQuit.connect(
        main_presenter.save_state
    )

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())