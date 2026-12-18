from __future__ import annotations

import threading
from pathlib import Path
from time import perf_counter
from typing import TYPE_CHECKING

import numpy as np

from face3d.domain.contracts import FaceDepthModelInterface
from face3d.domain.enums import DepthMode
from face3d.domain.errors import (
    CancelledError,
    InferenceError,
    ModelNotLoadedError,
)
from face3d.domain.models import DepthMap, ImageInput, ModelInfo
from face3d.infrastructure.inference.image_preprocessing import (
    prepare_rgb_image,
)

if TYPE_CHECKING:
    import onnxruntime as ort


DEPTH_SIZE = 128
IMAGENET_MEAN = np.array(
    [0.485, 0.456, 0.406],
    dtype=np.float32,
).reshape(1, 1, 3)
IMAGENET_STD = np.array(
    [0.229, 0.224, 0.225],
    dtype=np.float32,
).reshape(1, 1, 3)


class OnnxFaceDepthModel(FaceDepthModelInterface):
    """ImageNet-preprocessed CPU inference for the supplied depth model."""

    def __init__(self, model_path: str | Path) -> None:
        self._model_path = Path(model_path)
        self._session: ort.InferenceSession | None = None
        self._load_lock = threading.Lock()

    def load_weights(self, path: str | Path) -> None:
        model_path = Path(path)
        if not model_path.is_file():
            raise FileNotFoundError(f"Depth model not found: {model_path}")

        try:
            import onnxruntime as ort
        except ImportError as exc:
            raise RuntimeError(
                "ONNX Runtime is missing. Install project dependencies "
                "with `python -m pip install -r requirements.txt`."
            ) from exc

        with self._load_lock:
            if self._model_path == model_path and self._session is not None:
                return
            self._session = ort.InferenceSession(
                str(model_path),
                providers=["CPUExecutionProvider"],
            )
            self._model_path = model_path

    def predict_depth(
        self,
        image: ImageInput,
        *,
        cancel: threading.Event | None = None,
    ) -> DepthMap:
        _check_cancelled(cancel)
        if self._session is None:
            self.load_weights(self._model_path)

        session = self._session
        if session is None:
            raise ModelNotLoadedError("Depth model weights are not loaded.")

        rgb, _ = prepare_rgb_image(image)
        normalized = rgb.astype(np.float32) / 255.0
        normalized = (normalized - IMAGENET_MEAN) / IMAGENET_STD
        input_tensor = np.expand_dims(
            np.transpose(normalized, (2, 0, 1)),
            axis=0,
        ).astype(np.float32)

        inference_started = perf_counter()
        try:
            prediction = session.run(
                [session.get_outputs()[0].name],
                {session.get_inputs()[0].name: input_tensor},
            )[0]
        except Exception as exc:
            raise InferenceError(f"Depth model inference failed: {exc}") from exc

        values = np.squeeze(prediction).astype(np.float32)
        if values.shape != (DEPTH_SIZE, DEPTH_SIZE):
            raise InferenceError(
                f"Unexpected depth map size: {values.shape}; "
                f"expected {(DEPTH_SIZE, DEPTH_SIZE)}."
            )
        if not np.isfinite(values).all():
            raise InferenceError("Depth map contains NaN or infinite values.")
        values = np.clip(values, 0.0, 1.0)
        _check_cancelled(cancel)
        depth_map = DepthMap(
            values=values,
            mode=DepthMode.RELATIVE,
            width=DEPTH_SIZE,
            height=DEPTH_SIZE,
            inference_time_ms=(perf_counter() - inference_started) * 1000,
        )
        depth_map.validate()
        return depth_map

    def is_ready(self) -> bool:
        return self._session is not None

    def unload(self) -> None:
        with self._load_lock:
            self._session = None

    def get_info(self) -> ModelInfo:
        return ModelInfo(
            name="Face Depth ONNX",
            version="1.0",
            backend="onnxruntime",
            device="CPU",
        )


def _check_cancelled(cancel: threading.Event | None) -> None:
    if cancel is not None and cancel.is_set():
        raise CancelledError("Reconstruction was cancelled.")
