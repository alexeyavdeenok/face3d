# Face3D Studio

Десктопное приложение для автоматической реконструкции лица человека по фотографиям
в текстурированную 3D-модель с корректной полигональной топологией.

**Статус:** активная разработка. Домен (контракты и DTO) зафиксирован,
реализован базовый UI-слой с использованием Mock API.
Остальные слои находятся в разработке.
См. таблицу [«Что готово»](#что-готово).

---

## Оглавление

- [Зачем это нужно](#зачем-это-нужно)
- [Архитектура](#архитектура)
- [Структура проекта](#структура-проекта)
- [Что готово](#что-готово)
- [Быстрый старт](#быстрый-старт)
- [Как контрибьютить](#как-контрибьютить)
- [Документация](#документация)

---

## Зачем это нужно

Создание 3D-модели лица вручную — это дни работы 3D-художника: восстановление геометрии,
текстурирование, ретопология, удаление аксессуаров (очки, шляпы, маски) и восстановление
скрытых участков кожи. Продукт автоматизирует эти этапы и сокращает время до
**нескольких минут или часов**, возвращая готовую к интеграции в Unreal Engine, Unity
или VFX-конвейер модель.

Подробнее о целях и требованиях — в исходном описании продукта (см. `docs/`).

---

## Архитектура

Проект построен по **слоистой архитектуре** с правилом зависимостей:
`domain` ← `application` ← `infrastructure` / `ui`, плюс `composition` — место
сборки конкретных реализаций.

Ключевая идея — **гибридный инференс**:

- основной режим — **удалённый** (тонкий клиент + ML-сервис в Docker на GPU);
- опциональный — **локальный** (in-process, для offline и приватности);
- выбор реализации — по конфигу, без переписывания UI и бизнес-логики.

### Архитектура UI

Пользовательский интерфейс реализуется на **PySide6 и Qt Quick (QML)**
с использованием архитектурного паттерна **MVP (Model–View–Presenter)**.

Основные элементы UI-слоя:

- `adapters/` — взаимодействие между QML и Python;
- `presenters/` — логика взаимодействия пользователя с интерфейсом;
- `views/` — обновление представлений;
- `view_interfaces/` — контракты представлений;
- `state/` — хранение состояния экранов;
- `workers/` — выполнение длительных операций в отдельных потоках;
- `mocks/` — временные реализации Application API;
- `qml/` — экраны, компоненты и стили интерфейса.

На текущем этапе UI взаимодействует с Mock API, что позволяет
разрабатывать и тестировать интерфейс независимо от ML-бэкенда.

Диаграммы (C4 L1–L2, UML классов, UML sequence) —
в [`docs/architecture/`](docs/architecture/).

---

## Структура проекта

```text
face3d/
├── src/face3d/
│   ├── __main__.py                # точка входа приложения
│   ├── domain/                    # контракты (ABC/Protocol) и DTO
│   │   ├── contracts.py
│   │   ├── models.py
│   │   ├── errors.py
│   │   └── enums.py
│   ├── application/               # оркестрация
│   │   ├── api/                   # контракты Application API
│   │   └── dto/                   # объекты передачи данных
│   ├── infrastructure/            # инфраструктурные адаптеры
│   │   ├── inference/             # RemoteBackend, LocalBackend
│   │   ├── persistence/           # JobRepository
│   │   ├── viewing/               # MeshViewer
│   │   └── export/                # MeshExporter
│   ├── ui/                        # PySide6 / QML
│   │   ├── adapters/              # адаптеры QML — Python
│   │   ├── presenters/            # презентеры экранов
│   │   ├── views/                 # представления
│   │   ├── view_interfaces/       # контракты представлений
│   │   ├── state/                 # состояние интерфейса
│   │   ├── workers/               # фоновые операции
│   │   ├── mocks/                 # тестовые реализации API
│   │   └── qml/
│   │       ├── Main.qml           # главное окно
│   │       ├── screens/           # экраны приложения
│   │       ├── components/        # переиспользуемые компоненты
│   │       ├── styles/            # стили и цветовая палитра
│   │       ├── assets/            # ресурсы интерфейса
│   │       └── playground/        # тестирование QML-компонентов
│   ├── config/                    # pydantic-settings
│   └── composition/               # DI-контейнер и сборка зависимостей
├── tests/
│   ├── unit/
│   ├── integration/
│   └── e2e/
├── docs/
│   └── architecture/              # диаграммы и README
├── requirements.txt               # зависимости проекта
├── pytest.ini                     # конфигурация тестирования
└── README.md
```

---

## Что готово

| Модуль | Файл | Статус | Что внутри |
|---|---|---|---|
| Домен — перечисления | `domain/enums.py` | ✅ готово | `DepthMode`, `BackendKind`, `JobStatus` |
| Домен — ошибки | `domain/errors.py` | ✅ готово | `Face3DError` и наследники (`InvalidInputError`, `ModelNotLoadedError`, `InferenceError`, `CancelledError`, `PersistenceError`, `ExportError`) |
| Домен — DTO | `domain/models.py` | ✅ готово | `ReconstructionConfig`, `DepthMap`, `FaceMesh`, `ModelInfo`, `ReconstructionResult`, `ReconstructionJob`, тип-алиасы (`ImageInput`, `ProgressFn`, …) |
| Домен — контракты | `domain/contracts.py` | ✅ готово | `FaceReconstructionInterface`, `FaceDepthModelInterface`, `FaceMeshReconstructorInterface`, `JobRepository` (ABC); `MeshViewer`, `MeshExporter` (Protocol) |
| Application — API | `application/api/` | 🟡 в разработке | Контракты взаимодействия UI с прикладным слоем |
| Application — сервисы | `application/` | ⬜ не начато | `ReconstructionService`, `BackendRouter`, `ImagePreprocessor` |
| Infrastructure — remote-бэкенд | `infrastructure/inference/remote_backend.py` | ⬜ не начато | HTTP-клиент к Inference API |
| Infrastructure — local-бэкенд | `infrastructure/inference/local_backend.py` | ⬜ не начато | Опциональный in-process фасад |
| Infrastructure — репозиторий | `infrastructure/persistence/` | ⬜ не начато | `InMemoryJobRepository`, `SqlAlchemyJobRepository` |
| Infrastructure — вьюеры | `infrastructure/viewing/` | ⬜ не начато | `BrowserMeshViewer`, `QtMeshViewer` |
| Infrastructure — экспорт | `infrastructure/export/` | ⬜ не начато | Экспорт 3D-моделей |
| UI — архитектура MVP | `ui/` | ✅ базовая реализация | Presenter, View, Adapter, Store |
| UI — реконструкция | `ui/qml/screens/ReconstructionScreen.qml` | 🟡 в разработке | Загрузка фотографий, настройки, генерация, отображение результата |
| UI — история | `ui/qml/screens/HistoryScreen.qml` | 🟡 в разработке | Таблица записей, фильтрация, сортировка, просмотр и удаление |
| UI — Mock API | `ui/mocks/` | ✅ базовая реализация | Имитация работы прикладного слоя |
| UI — фоновые операции | `ui/workers/` | 🟡 в разработке | Асинхронная генерация через QThread |
| Composition | `composition/` | 🟡 в разработке | Сборка зависимостей, подключение Mock API |
| Точка входа | `__main__.py` | ✅ готово для Mock API | Запуск десктопного приложения |
| Тестирование | `tests/` | 🟡 в разработке | Unit-тесты UI-слоя |

### Текущие возможности приложения

- Загрузка и удаление фотографий.
- Просмотр загруженных фотографий.
- Изменение параметров реконструкции.
- Имитация асинхронной генерации 3D-модели.
- Отображение успешного результата и ошибок.
- Повторная генерация.
- Просмотр истории реконструкций.
- Фильтрация и сортировка записей истории.
- Удаление записей истории.
- Адаптивная компоновка интерфейса.

Реальная реконструкция, обрезка фотографий, просмотр 3D-моделей,
экспорт и постоянное хранение истории пока не реализованы полностью.

---

## Быстрый старт

### Требования

- Python **3.11+**
- Git
- pip + venv

### Установка и запуск на Windows (PowerShell)

```powershell
git clone git@github.com:alexeyavdeenok/face3d.git
cd face3d

python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt

$env:PYTHONPATH = "src"
python -m face3d
```

На текущем этапе приложение работает через Mock API.
Для запуска не требуется ML-бэкенд, Docker или GPU.

### Повторный запуск

```powershell
.\.venv\Scripts\Activate.ps1
$env:PYTHONPATH = "src"
python -m face3d
```

### Запуск тестов

```powershell
python -m pytest
```

Запуск только тестов UI-слоя:

```powershell
python -m pytest tests/unit/ui -v
```

### Режимы тестирования интерфейса

В файле `src/face3d/__main__.py` можно изменить параметры Mock API:

```python
container = build_mock_container(
    force_error=False,
    generation_delay=3.0,
    seed_history=True,
)
```

| Параметр | Назначение |
|---|---|
| `force_error` | Имитация ошибки генерации при значении `True` |
| `generation_delay` | Длительность генерации в секундах |
| `seed_history` | Заполнение истории тестовыми записями |

История хранится в оперативной памяти и сбрасывается при перезапуске приложения.

---

## Как контрибьютить

### Правило зависимостей

- `domain/` **не импортирует** ничего из `application/`, `infrastructure/`,
  `ui/`, `composition/`.
- `application/` зависит **только** от `domain/`.
- `infrastructure/` реализует контракты из `domain/`.
- `ui/` зависит от `domain/` и `application/`, но **не** от `infrastructure/`.
- `composition/` отвечает за сборку конкретных реализаций.

Это правило будет проверяться линтером в CI (`import-linter`),
но соблюдать его нужно уже сейчас.

### Соглашения

- **Импорты:** абсолютные (`from face3d.domain.contracts import …`).
- **Стиль:** `ruff` (line-length 100), `mypy --strict` для `domain/`
  и `application/`.
- **Коммиты:** [Conventional Commits](https://www.conventionalcommits.org/) —
  `feat:`, `fix:`, `docs:`, `refactor:`, `test:`.
- **Ветки:** `feat/<краткое-имя>`, `fix/<краткое-имя>`.

### Работа с зависимостями

После добавления новых зависимостей необходимо обновить `requirements.txt`
из активированного виртуального окружения:

```bash
python -m pip freeze > requirements.txt
```

Перед коммитом необходимо проверить, что зависимости не содержат
локальных путей и несовместимых с целевыми платформами пакетов.

Виртуальное окружение `.venv/` не должно попадать в репозиторий.

### Как связаться с ML-разработчиком

Контракты `FaceDepthModelInterface` и `FaceMeshReconstructorInterface` — зона
ML-разработчика. Фасад `FaceReconstructionInterface` реализуется в двух вариантах:
`RemoteBackend` (наш код) и `LocalBackend` (склейка двух нижних контрактов).

Wire-контракт между клиентом и ML-сервисом (OpenAPI) — **пока не написан**.
Это следующий приоритет для коммуникации с ML.

---

## Документация

| Документ | Что внутри |
|---|---|
| [`docs/architecture/`](docs/architecture/) | C4 L1–L2, UML классов, UML sequence, README по рендерингу |
| `docs/architecture/c4-l1-context.puml` | Границы продукта и внешние системы |
| `docs/architecture/c4-l2-container.puml` | Контейнеры и зоны ответственности (клиент / ML) |
| `docs/architecture/uml-class-domain.puml` | Контракты и DTO домена |
| `docs/architecture/seq-reconstruct-remote.puml` | Сценарий remote-реконструкции |

---

## Лицензия

TBD.