from __future__ import annotations

import webbrowser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PySide6.QtCore import QUrl

from face3d.application.dto.history_dto import HistoryRecordDto
from face3d.domain.enums import JobStatus


class LocalPreviewApi:
    """Открывает локальные результаты Face3D в браузере."""

    def __init__(self) -> None:
        self._directory: TemporaryDirectory | None = None

    def open_photo_preview(self, photo_url: str) -> None:
        path = _local_path(photo_url)
        if path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp", ".bmp"}:
            raise ValueError("Неподдерживаемый формат фотографии.")
        _open_tab(path)

    def open_record_preview(self, record: HistoryRecordDto) -> None:
        if record.status != JobStatus.DONE or not record.model_path:
            raise ValueError("Результат реконструкции недоступен.")

        path = _local_path(record.model_path)
        if path.suffix.lower() != ".obj":
            raise ValueError("Для просмотра требуется модель OBJ.")

        try:
            data = path.read_bytes()
            if self._directory is None:
                self._directory = TemporaryDirectory(prefix="face3d-")
            # Для повторного просмотра той же модели используем готовую страницу.
            page = Path(self._directory.name) / (sha256(data).hexdigest() + ".html")
            if not page.is_file():
                html = _render_obj(data)
                temporary = page.with_suffix(".tmp")
                temporary.write_text(html, encoding="utf-8")
                temporary.replace(page)
        except OSError as exc:
            raise RuntimeError(
                "Не удалось прочитать OBJ или записать страницу просмотра."
            ) from exc

        _open_tab(page)


def _local_path(source: str) -> Path:
    url = QUrl(source)
    path = Path(url.toLocalFile() if url.isLocalFile() else source)
    if not path.is_file():
        raise ValueError(f"Файл не найден: {path.name}")
    return path


def _open_tab(path: Path) -> None:
    if not webbrowser.open_new_tab(path.resolve().as_uri()):
        raise RuntimeError("Не удалось открыть браузер по умолчанию.")


def _render_obj(data: bytes) -> str:
    try:
        import trimesh
        from trimesh.viewer import scene_to_html
    except ImportError as exc:
        raise RuntimeError("Для просмотра установите trimesh.") from exc

    try:
        mesh = trimesh.load_mesh(
            BytesIO(data), file_type="obj", process=False, skip_materials=True
        )
        if (
            mesh.is_empty
            or not len(mesh.faces)
            or not np.isfinite(mesh.vertices).all()
            or mesh.area <= 0
        ):
            raise ValueError("Нет корректной геометрии.")

        # В Face3D глубина растёт от камеры, а в Three.js камера смотрит вдоль −Z.
        # Отражаем только копию для просмотра, сохраняя левую и правую стороны.
        mesh.apply_transform(np.diag([1.0, 1.0, -1.0, 1.0]))
        mesh.apply_translation(-mesh.bounds.mean(axis=0))
        scene = mesh.scene()
        scene.set_camera(distance=mesh.scale * 1.25)
        html = scene_to_html(scene)
    except Exception as exc:
        raise ValueError("Не удалось построить 3D-сцену. Проверьте файл OBJ.") from exc

    return html.replace("</body>", _VIEWER_TOOLS + "</body>", 1)


# Дополняем готовый просмотрщик trimesh. Сторонние скрипты не загружаются.
_VIEWER_TOOLS = """
<style>
  #tools { position:fixed; top:16px; left:16px; right:16px; pointer-events:none;
           font:14px system-ui,sans-serif; color:#27345e; user-select:none }
  #tools button { pointer-events:auto; background:white; color:#344bbb;
                  padding:9px 14px; border:1px solid #c9d2fa; border-radius:12px;
                  font:inherit; cursor:pointer; margin:0 6px 6px 0 }
  #tools button:hover { background:#e8edff }
  #hint { position:fixed; bottom:14px; left:0; right:0; text-align:center }
</style>
<div id="tools">
  <button id="resetView" hidden>Анфас</button>
  <button id="colors" hidden>Без цвета</button>
  <div id="hint">Загрузка модели…</div>
</div>
<script>
(() => {
  document.title = "Face3D — просмотр модели";
  document.documentElement.lang = "ru";
  const hint = document.getElementById("hint");
  const reset = document.getElementById("resetView");
  const colors = document.getElementById("colors");
  const start = performance.now();

  function setup() {
    if (!window.controls || !window.scene || !window.THREE) {
      if (performance.now() - start < 10000) return requestAnimationFrame(setup);
      hint.textContent = "Если модель не видна, проверьте поддержку WebGL в браузере.";
      return;
    }
    const meshes = [];
    scene.traverse(obj => {
      if (!obj.isMesh) return;
      obj.geometry.computeVertexNormals();
      obj.material.flatShading = false;
      obj.material.side = THREE.DoubleSide;
      obj.material.needsUpdate = true;
      if (obj.geometry.getAttribute("color")) meshes.push(obj);
    });
    scene.background = new THREE.Color(0xf4f6fc);
    const fill = new THREE.AmbientLight(0xffffff, 1.15);
    const key = new THREE.DirectionalLight(0xffffff, 0);
    key.position.set(-1, 1, 0.6);
    scene.add(fill, key);
    renderer.outputEncoding = THREE.sRGBEncoding;
    reset.hidden = false;
    reset.onclick = () => { controls.reset(); render(); };
    colors.hidden = !meshes.length;
    colors.onclick = () => {
      const enabled = !meshes[0].material.vertexColors;
      for (const mesh of meshes) {
        mesh.material.vertexColors = enabled;
        mesh.material.color.setHex(enabled ? 0xffffff : 0xaaaaaa);
        mesh.material.needsUpdate = true;
      }
      fill.intensity = enabled ? 1.15 : 0.32;
      key.intensity = enabled ? 0 : 2.4;
      colors.textContent = enabled ? "Без цвета" : "С цветом";
      render();
    };
    hint.textContent = "Левая кнопка — вращение · Колесо — масштаб · Правая кнопка — сдвиг";
    render();
  }
  setup();
})();
</script>
"""