from datetime import datetime
from pathlib import Path

from face3d.domain.enums import JobStatus

from face3d.application.dto.history_dto import (
    HistoryRecordDto,
)

from face3d.composition.container import Container

from face3d.ui.mocks.record_storage import (
    MockRecordStorage,
)

from face3d.ui.mocks.apis import (
    MockGenerationApi,
    MockHistoryApi,
    MockSettingsApi,
    MockPreviewApi,
    MockExportApi,
    MockUiStateApi,
)


def build_mock_records() -> list[HistoryRecordDto]:
    """Создаёт демонстрационные записи истории."""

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
        else None
    )

    return [
        HistoryRecordDto(
            id="105",
            created_at=datetime(
                2026, 12, 17, 15, 30
            ).astimezone(),
            status=JobStatus.DONE,
            duration_seconds=14.0,
            preview_url=photo_url,
            info_text=(
                "Реконструкция успешно завершена."
            ),
        ),

        HistoryRecordDto(
            id="104",
            created_at=datetime(
                2026, 12, 17, 12, 15
            ).astimezone(),
            status=JobStatus.DONE,
            duration_seconds=21.0,
            preview_url=photo_url,
            info_text=(
                "Реконструкция успешно завершена."
            ),
        ),

        HistoryRecordDto(
            id="103",
            created_at=datetime(
                2026, 12, 16, 16, 45
            ).astimezone(),
            status=JobStatus.FAILED,
            duration_seconds=5.0,
            preview_url=photo_url,
            info_text=(
                "Не удалось обнаружить лицо."
            ),
        ),

        HistoryRecordDto(
            id="102",
            created_at=datetime(
                2026, 12, 15, 14, 20
            ).astimezone(),
            status=JobStatus.DONE,
            duration_seconds=32.0,
            preview_url=photo_url,
            info_text=(
                "Реконструкция успешно завершена."
            ),
        ),

        HistoryRecordDto(
            id="101",
            created_at=datetime(
                2026, 12, 15, 10, 10
            ).astimezone(),
            status=JobStatus.FAILED,
            duration_seconds=8.0,
            preview_url=photo_url,
            info_text=(
                "Недостаточное качество фотографии."
            ),
        ),

        HistoryRecordDto(
            id="100",
            created_at=datetime(
                2026, 12, 14, 11, 0
            ).astimezone(),
            status=JobStatus.DONE,
            duration_seconds=18.0,
            preview_url=photo_url,
            info_text=(
                "Реконструкция успешно завершена."
            ),
        ),
    ]


def build_mock_container(
    force_error: bool = False,
    generation_delay: float = 2.0,
    seed_history: bool = False,
) -> Container:
    """Собирает приложение с тестовыми реализациями API."""

    records = (
        build_mock_records()
        if seed_history
        else []
    )

    record_storage = MockRecordStorage(
        records=records,
    )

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