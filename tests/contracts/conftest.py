from __future__ import annotations

from collections.abc import Callable

import pytest

from face3d.application.dto.generation_dto import (
    GenerationParameterDto,
    GenerationRequestDto,
)
from face3d.composition.bootstrap import build_mock_container
from face3d.composition.container import Container
from face3d.domain.enums import JobStatus


ContainerFactory = Callable[[], Container]


def create_mock_container() -> Container:
    return build_mock_container(
        force_error=False,
        generation_delay=0.0,
        seed_history=False,
    )


CONTAINER_FACTORIES: dict[str, ContainerFactory] = {
    "mock": create_mock_container,
}


@pytest.fixture(
    params=tuple(CONTAINER_FACTORIES),
)
def api_container(request) -> Container:
    factory = CONTAINER_FACTORIES[request.param]

    return factory()


@pytest.fixture
def photo_url(tmp_path) -> str:
    from PIL import Image

    path = tmp_path / "photo.png"

    image = Image.new(
        mode="RGB",
        size=(128, 128),
        color=(180, 140, 120),
    )

    image.save(path)

    return path.as_uri()


@pytest.fixture
def generation_request(
    api_container,
    photo_url,
) -> GenerationRequestDto:

    settings = api_container.settings_api.get_settings()

    parameters = tuple(
        GenerationParameterDto(
            key=setting.key,
            value=setting.value,
        )
        for setting in settings
    )

    return GenerationRequestDto(
        photo_urls=(photo_url,),
        parameters=parameters,
    )


@pytest.fixture
def completed_record(
    api_container,
    generation_request,
):
    result = api_container.generation_api.start_generation(
        generation_request,
    )

    assert result.status == JobStatus.DONE
    assert result.record_id is not None

    record = api_container.history_api.get_record(
        result.record_id,
    )

    assert record is not None

    return record