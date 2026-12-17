from pathlib import Path

from face3d.composition.container import Container

from face3d.ui.mocks.record_storage import MockRecordStorage

from face3d.ui.mocks.apis import (
    MockGenerationApi,
    MockHistoryApi,
    MockSettingsApi,
    MockPreviewApi,
    MockExportApi,
    MockUiStateApi,
)


def build_mock_records() -> list[dict]:
    photo_path = (
        Path(__file__).resolve().parents[1]
        / "ui"
        / "qml"
        / "assets"
        / "test_photo.jpg"
    )

    photo_url = (
        photo_path.as_uri()
        if photo_path.is_file()
        else ""
    )

    return [
        {
            "id": "105",
            "date": "17.12.2026",
            "status": "Выполнено",
            "duration": "14с",
            "imageUrl": photo_url,
            "model_path": None,
            "info_text": "Реконструкция успешно завершена.",
        },
        {
            "id": "104",
            "date": "17.12.2026",
            "status": "Выполнено",
            "duration": "21с",
            "imageUrl": photo_url,
            "model_path": None,
            "info_text": "Реконструкция успешно завершена.",
        },
        {
            "id": "103",
            "date": "16.12.2026",
            "status": "Ошибка",
            "duration": "5с",
            "imageUrl": photo_url,
            "model_path": None,
            "info_text": "Не удалось обнаружить лицо.",
        },
        {
            "id": "102",
            "date": "15.12.2026",
            "status": "Выполнено",
            "duration": "32с",
            "imageUrl": photo_url,
            "model_path": None,
            "info_text": "Реконструкция успешно завершена.",
        },
        {
            "id": "101",
            "date": "15.12.2026",
            "status": "Ошибка",
            "duration": "8с",
            "imageUrl": photo_url,
            "model_path": None,
            "info_text": "Недостаточное качество фотографии.",
        },
        {
            "id": "100",
            "date": "14.12.2026",
            "status": "Выполнено",
            "duration": "18с",
            "imageUrl": photo_url,
            "model_path": None,
            "info_text": "Реконструкция успешно завершена.",
        },
    ]


def build_mock_container(
    force_error: bool = False,
    generation_delay: float = 2.0,
    seed_history: bool = False,
) -> Container:

    records = (
        build_mock_records()
        if seed_history
        else []
    )

    record_storage = MockRecordStorage(records)

    return Container(
        generation_api=MockGenerationApi(
            storage=record_storage,
            force_error=force_error,
            delay=generation_delay,
        ),
        settings_api=MockSettingsApi(),
        history_api=MockHistoryApi(
            storage=record_storage,
        ),
        preview_api=MockPreviewApi(),
        export_api=MockExportApi(),
        ui_state_api=MockUiStateApi(),
    )