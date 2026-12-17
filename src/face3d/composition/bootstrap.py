from face3d.composition.container import Container

from face3d.ui.mocks.record_storage import MockRecordStorage

from face3d.ui.mocks.apis import (
    MockGenerationApi,
    MockSettingsApi,
    MockHistoryApi,
    MockPreviewApi,
    MockExportApi,
    MockUiStateApi,
)


def build_mock_container(
    force_error: bool = False,
    generation_delay: float = 2.0,
) -> Container:

    storage = MockRecordStorage()

    return Container(
        generation_api=MockGenerationApi(
            storage=storage,
            force_error=force_error,
            delay=generation_delay,
        ),
        settings_api=MockSettingsApi(),
        history_api=MockHistoryApi(storage),
        preview_api=MockPreviewApi(),
        export_api=MockExportApi(),
        ui_state_api=MockUiStateApi(),
    )