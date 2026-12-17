import sys
from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle

from face3d.composition.bootstrap import build_mock_container

from face3d.ui.adapters.main_view_adapter import MainViewAdapter
from face3d.ui.adapters.generation_view_adapter import GenerationViewAdapter
from face3d.ui.adapters.history_view_adapter import HistoryViewAdapter

from face3d.ui.presenters.main_presenter import MainPresenter
from face3d.ui.presenters.generation_presenter import GenerationPresenter
from face3d.ui.presenters.history_presenter import HistoryPresenter

from face3d.ui.views.main_view import MainView
from face3d.ui.views.generation_view import GenerationView
from face3d.ui.views.history_view import HistoryView

from face3d.ui.state.main_screen_store import MainScreenStore
from face3d.ui.state.navigation_store import NavigationStore
from face3d.ui.state.settings_store import SettingsStore
from face3d.ui.state.history_screen_store import HistoryScreenStore

from face3d.ui.workers.qt_generation_executor import QtGenerationExecutor


def main() -> int:
    # ==========================================
    # Инициализация приложения
    # ==========================================

    app = QGuiApplication(sys.argv)

    app.setApplicationName("Face3D")
    app.setOrganizationName("Face3D")

    QQuickStyle.setStyle("Basic")

    engine = QQmlApplicationEngine()

    # ==========================================
    # Application API
    # ==========================================

    container = build_mock_container(
        force_error=False,
        generation_delay=3.0,
        seed_history=True,
    )

    # ==========================================
    # Хранилища состояния
    # ==========================================

    navigation_store = NavigationStore()
    main_screen_store = MainScreenStore()
    settings_store = SettingsStore()
    history_screen_store = HistoryScreenStore()

    # ==========================================
    # Адаптеры
    # ==========================================

    main_adapter = MainViewAdapter()
    generation_adapter = GenerationViewAdapter()
    history_adapter = HistoryViewAdapter()

    # ==========================================
    # Представления
    # ==========================================

    main_view = MainView(main_adapter)

    generation_view = GenerationView(
        generation_adapter
    )

    history_view = HistoryView(
        history_adapter
    )

    # ==========================================
    # Исполнитель генерации
    # ==========================================

    generation_executor = QtGenerationExecutor(
        container.generation_api
    )

    # ==========================================
    # Главный Presenter
    # ==========================================

    main_presenter = MainPresenter(
        view=main_view,
        ui_state_api=container.ui_state_api,
        navigation_store=navigation_store,
        screen_store=main_screen_store,
    )

    # ==========================================
    # Presenter экрана реконструкции
    # ==========================================

    generation_presenter = GenerationPresenter(
        view=generation_view,
        generation_api=container.generation_api,
        settings_api=container.settings_api,
        history_api=container.history_api,
        preview_api=container.preview_api,
        export_api=container.export_api,
        executor=generation_executor,
        screen_store=main_screen_store,
        settings_store=settings_store,
        navigate_to_history=main_presenter.open_history,
        save_state=main_presenter.save_state,
    )

    # ==========================================
    # Presenter экрана истории
    # ==========================================

    history_presenter = HistoryPresenter(
        view=history_view,
        history_api=container.history_api,
        preview_api=container.preview_api,
        export_api=container.export_api,
        store=history_screen_store,
    )

    # ==========================================
    # Связывание адаптеров и Presenter
    # ==========================================

    main_adapter.bind_presenter(
        main_presenter
    )

    generation_adapter.bind_presenter(
        generation_presenter
    )

    history_adapter.bind_presenter(
        history_presenter
    )

    # ==========================================
    # Пути к QML
    # ==========================================

    qml_dir = (
        Path(__file__).resolve().parent
        / "ui"
        / "qml"
    )

    main_qml = qml_dir / "Main.qml"

    if not main_qml.is_file():
        print(
            f"QML file not found: {main_qml}",
            file=sys.stderr,
        )
        return 1

    engine.addImportPath(str(qml_dir))

    # ==========================================
    # Передача адаптеров в QML
    # ==========================================

    engine.setInitialProperties({
        "mainAdapter": main_adapter,
        "generationAdapter": generation_adapter,
        "historyAdapter": history_adapter,
    })

    # ==========================================
    # Загрузка главного окна
    # ==========================================

    engine.load(
        QUrl.fromLocalFile(str(main_qml))
    )

    if not engine.rootObjects():
        print(
            "Failed to load Main.qml",
            file=sys.stderr,
        )
        return 1

    # ==========================================
    # Инициализация состояния
    # ==========================================

    main_presenter.initialize()

    generation_presenter.initialize()

    # История обновляется через HistoryScreen.qml
    # при переходе на соответствующий экран.

    # ==========================================
    # Сохранение состояния при завершении
    # ==========================================

    app.aboutToQuit.connect(
        main_presenter.save_state
    )

    # ==========================================
    # Запуск приложения
    # ==========================================

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())