from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

from face3d.domain.errors import InvalidInputError
from face3d.domain.models import ImageInput


MODEL_INPUT_SIZE = 512


def prepare_rgb_image(image: ImageInput) -> tuple[np.ndarray, str | None]:
    if isinstance(image, Image.Image):
        source = image.convert("RGB")
        source_name = None
    elif isinstance(image, np.ndarray):
        if image.ndim != 3 or image.shape[2] not in (3, 4):
            raise InvalidInputError(
                "Image arrays must have RGB or RGBA channels."
            )
        source = Image.fromarray(image).convert("RGB")
        source_name = None
    else:
        path = Path(image)
        if not path.is_file():
            raise InvalidInputError(f"Photo not found: {path}")
        try:
            with Image.open(path) as opened:
                source = opened.convert("RGB")
        except (OSError, ValueError) as exc:
            raise InvalidInputError(f"Could not read photo: {path}") from exc
        source_name = path.name

    fitted = ImageOps.fit(
        source,
        (MODEL_INPUT_SIZE, MODEL_INPUT_SIZE),
        method=Image.Resampling.LANCZOS,
        centering=(0.5, 0.5),
    )
    return np.asarray(fitted, dtype=np.uint8), source_name
