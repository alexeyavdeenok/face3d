from __future__ import annotations

import threading
from pathlib import Path

import numpy as np

from face3d.domain.contracts import FaceMeshReconstructorInterface
from face3d.domain.errors import CancelledError, InvalidInputError
from face3d.domain.models import (
    DepthMap,
    FaceMesh,
    ImageInput,
    ReconstructionConfig,
)
from face3d.infrastructure.inference.image_preprocessing import (
    prepare_rgb_image,
)


MAX_DEPTH_JUMP = 0.1


class MediaPipeFaceMeshReconstructor(FaceMeshReconstructorInterface):
    """Uses MediaPipe face landmarks to mask and triangulate a depth map."""

    def __init__(self, face_landmarker_path: str | Path) -> None:
        self._face_landmarker_path = Path(face_landmarker_path)

    def reconstruct(
        self,
        image: ImageInput,
        depth_map: DepthMap,
        config: ReconstructionConfig,
        *,
        cancel: threading.Event | None = None,
    ) -> FaceMesh:
        _check_cancelled(cancel)
        depth_map.validate()
        if not self._face_landmarker_path.is_file():
            raise FileNotFoundError(
                f"Face landmarker not found: {self._face_landmarker_path}"
            )

        rgb, _ = prepare_rgb_image(image)
        landmarks = self._detect_landmarks(rgb)
        _check_cancelled(cancel)

        try:
            import cv2
        except ImportError as exc:
            raise RuntimeError(
                "OpenCV is missing. Install project dependencies with "
                "`python -m pip install -r requirements.txt`."
            ) from exc

        height, width = depth_map.values.shape
        landmark_points = np.clip(
            landmarks * np.array([width, height], dtype=np.float32),
            [0, 0],
            [width - 1, height - 1],
        ).astype(np.int32)
        hull = cv2.convexHull(landmark_points)
        face_mask = np.zeros((height, width), dtype=np.uint8)
        cv2.fillConvexPoly(face_mask, hull, 255)
        if np.count_nonzero(face_mask) < config.min_face_pixels:
            raise InvalidInputError("Detected face mask is too small.")

        rgb_small = cv2.resize(
            rgb,
            (width, height),
            interpolation=cv2.INTER_AREA,
        )
        sampled_rows = _sample_coordinates(height, config.mesh_stride)
        sampled_columns = _sample_coordinates(width, config.mesh_stride)
        sampled_mask = np.zeros((height, width), dtype=bool)
        sampled_mask[np.ix_(sampled_rows, sampled_columns)] = (
            face_mask[np.ix_(sampled_rows, sampled_columns)] > 0
        )

        valid_indices = np.flatnonzero(sampled_mask.ravel())
        vertex_map = np.full(height * width, -1, dtype=np.int32)
        vertex_map[valid_indices] = np.arange(
            len(valid_indices),
            dtype=np.int32,
        )

        depth = depth_map.values
        z = 1.0 + (1.0 - depth) * config.depth_range
        focal_length = config.focal_length_px
        if focal_length is None:
            focal_length = width / (
                2.0 * np.tan(np.radians(config.hfov_deg / 2.0))
            )
        center_x = (width - 1) / 2.0
        center_y = (height - 1) / 2.0
        u, v = np.meshgrid(np.arange(width), np.arange(height))
        points = np.stack(
            (
                (u - center_x) * z / focal_length,
                -(v - center_y) * z / focal_length,
                z,
            ),
            axis=-1,
        )
        vertices = points.reshape(-1, 3)[valid_indices].astype(np.float32)
        colors = rgb_small.reshape(-1, 3)[valid_indices].astype(np.float32)
        colors = (colors - 127.5) * config.contrast + 127.5
        colors *= config.brightness
        colors = np.clip(colors, 0, 255) / 255.0
        colors = np.power(colors, config.gamma) * 255.0
        vertex_colors = np.clip(colors, 0, 255).astype(np.uint8)

        max_depth_jump = (
            MAX_DEPTH_JUMP
            if config.max_depth_jump is None
            else config.max_depth_jump
        )
        faces: list[list[int]] = []
        for row_index in range(len(sampled_rows) - 1):
            _check_cancelled(cancel)
            row, next_row = sampled_rows[row_index : row_index + 2]
            for column_index in range(len(sampled_columns) - 1):
                column, next_column = sampled_columns[
                    column_index : column_index + 2
                ]
                p00 = row * width + column
                p01 = row * width + next_column
                p10 = next_row * width + column
                p11 = next_row * width + next_column
                pixel_indices = (p00, p01, p10, p11)
                if any(vertex_map[index] < 0 for index in pixel_indices):
                    continue

                z00 = depth[row, column]
                z01 = depth[row, next_column]
                z10 = depth[next_row, column]
                z11 = depth[next_row, next_column]
                a, b, c, d = (
                    int(vertex_map[index])
                    for index in pixel_indices
                )
                first_jump = max(
                    abs(z00 - z01),
                    abs(z00 - z10),
                    abs(z01 - z10),
                )
                second_jump = max(
                    abs(z01 - z10),
                    abs(z01 - z11),
                    abs(z10 - z11),
                )
                if first_jump <= max_depth_jump:
                    faces.append([a, b, c])
                if second_jump <= max_depth_jump:
                    faces.append([b, d, c])

        if not faces:
            raise InvalidInputError("Could not build any face mesh triangles.")
        mesh = FaceMesh(
            vertices=vertices,
            faces=np.asarray(faces, dtype=np.int32),
            vertex_colors=vertex_colors,
        )
        mesh.validate()
        return mesh

    def export_mesh(
        self,
        mesh: FaceMesh,
        path: str | Path,
    ) -> Path:
        mesh.validate()
        target = Path(path)
        if target.suffix.lower() not in {".obj", ".ply"}:
            raise ValueError("Mesh export supports only .obj and .ply files.")

        try:
            import trimesh
        except ImportError as exc:
            raise RuntimeError(
                "Trimesh is missing. Install project dependencies with "
                "`python -m pip install -r requirements.txt`."
            ) from exc

        target.parent.mkdir(parents=True, exist_ok=True)
        vertex_colors = mesh.vertex_colors
        rgba = (
            np.column_stack(
                (
                    vertex_colors,
                    np.full(len(vertex_colors), 255, dtype=np.uint8),
                )
            )
            if vertex_colors is not None
            else None
        )
        trimesh_mesh = trimesh.Trimesh(
            vertices=mesh.vertices,
            faces=mesh.faces,
            vertex_colors=rgba,
            process=False,
        )
        trimesh_mesh.export(target)
        return target

    def _detect_landmarks(self, rgb: np.ndarray) -> np.ndarray:
        try:
            import mediapipe as mp
            from mediapipe.tasks import python
            from mediapipe.tasks.python import vision
        except ImportError as exc:
            raise RuntimeError(
                "MediaPipe is missing. Install project dependencies with "
                "`python -m pip install -r requirements.txt`."
            ) from exc

        options = vision.FaceLandmarkerOptions(
            base_options=python.BaseOptions(
                model_asset_path=str(self._face_landmarker_path.resolve())
            ),
            running_mode=vision.RunningMode.IMAGE,
            num_faces=1,
        )
        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb,
        )
        with vision.FaceLandmarker.create_from_options(options) as landmarker:
            result = landmarker.detect(mp_image)

        if not result.face_landmarks:
            raise InvalidInputError("MediaPipe did not detect a face.")
        return np.asarray(
            [
                (landmark.x, landmark.y)
                for landmark in result.face_landmarks[0]
            ],
            dtype=np.float32,
        )


def _sample_coordinates(size: int, stride: int) -> list[int]:
    coordinates = list(range(0, size, stride))
    if coordinates[-1] != size - 1:
        coordinates.append(size - 1)
    return coordinates


def _check_cancelled(cancel: threading.Event | None) -> None:
    if cancel is not None and cancel.is_set():
        raise CancelledError("Reconstruction was cancelled.")
