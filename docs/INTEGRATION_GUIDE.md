# Face3D Studio — Integration Guide

## 1. Назначение

Документ предназначен для разработчиков реальной
прикладной логики Face3D Studio.

Он описывает порядок подключения ML-моделей,
хранилищ данных, экспорта и предпросмотра
к существующему пользовательскому интерфейсу.

Перед началом разработки необходимо ознакомиться с:

[Application API Contracts](API_CONTRACTS.md)

## 2. Технологический стек

- Python 3.11+.
- PySide6.
- Qt Quick / QML.
- NumPy.
- Pillow.
- ONNX Runtime.
- MediaPipe Tasks.
- OpenCV.
- Trimesh.
- Pytest.
- pytest-qt.
- pytest-cov.

Локальная реконструкция использует ONNX Runtime, MediaPipe Tasks,
OpenCV и Trimesh.

Целевые платформы:

- macOS;
- Windows.

Поддержка платформ должна подтверждаться тестированием
на соответствующих операционных системах.

## 3. Локальная реконструкция лица

При обычном запуске приложение использует `build_local_container`.
`OnnxFaceDepthModel` и `MediaPipeFaceMeshReconstructor` реализуют отдельные
доменные интерфейсы; `LocalFaceReconstruction` оркестрирует полный пайплайн.
ONNX-модель глубины загружается при первой генерации, а MediaPipe Face
Landmarker строит маску границ лица. Реконструкция принимает ровно одну
локальную фотографию. OBJ и PLY сохраняются в каталоге данных пользователя.
Файлы моделей входят в каталог инфраструктурного адаптера:

- `src/face3d/infrastructure/inference/assets/face_depth_model.onnx`;
- `src/face3d/infrastructure/inference/assets/face_landmarker.task`.

Настройки геометрии и цвета передаются из Settings API через generation
request в `ReconstructionConfig` (stride, перепад глубины, FOV, диапазон
глубины, порог маски и коррекция яркости/контраста/гаммы).

Для тестов UI без ML-библиотек доступен `build_mock_container`.

## 4. Архитектура проекта

```text
src/face3d/
├── domain/
├── application/
│   ├── api/
│   └── dto/
├── infrastructure/
├── composition/
│   ├── bootstrap.py
│   └── container.py
├── ui/
│   ├── adapters/
│   ├── mappers/
│   ├── mocks/
│   ├── presenters/
│   ├── state/
│   ├── view_interfaces/
│   ├── views/
│   ├── workers/
│   └── qml/
└── __main__.py
```

Некоторые инфраструктурные компоненты могут находиться
на стадии проектирования или реализации.

## 5. Ответственность архитектурных слоёв

### Domain

Содержит предметную область приложения:

- доменные модели;
- конфигурации реконструкции;
- статусы операций;
- доменные исключения;
- интерфейсы ML-моделей;
- интерфейсы репозиториев;
- интерфейсы экспорта и просмотра моделей.

Domain не должен зависеть от UI и конкретной инфраструктуры.

### Application

Содержит прикладные контракты и DTO.

Здесь определяется взаимодействие пользовательского
интерфейса с прикладной логикой.

Application может содержать сервисы и реализации
прикладных сценариев.

### Infrastructure

Содержит технические реализации:

- ML inference;
- локальные вычисления;
- удалённые вычисления;
- работу с файловой системой;
- базы данных;
- сериализацию;
- экспорт;
- технические компоненты предпросмотра.

### UI

Отвечает за:

- отображение данных;
- пользовательские действия;
- состояние экранов;
- навигацию;
- преобразование DTO;
- запуск длительной реконструкции в рабочем потоке.

UI не должен содержать алгоритмы ML-реконструкции.

### Composition

Отвечает за создание объектов и связывание зависимостей.

Только Composition Root должен определять,
какая конкретная реализация API используется.

## 5. Разделение ответственности разработчиков

### Разработчик UI

Отвечает за:

- QML;
- View;
- ViewAdapter;
- Presenter;
- UI Store;
- UI Mapper;
- QtGenerationExecutor;
- GenerationWorker;
- пользовательские сценарии;
- тестирование интерфейса.

### Разработчик прикладной логики

Отвечает за:

- реальные реализации Application API;
- ML-модели;
- обработку изображений;
- реконструкцию;
- сохранение результатов;
- экспорт;
- предпросмотр;
- обработку доменных ошибок;
- инфраструктурные компоненты;
- тестирование реальных реализаций.

### Совместная ответственность

- Application API;
- DTO;
- Domain Contracts;
- согласование параметров реконструкции;
- правила отмены;
- интеграционные тесты;
- изменения публичных контрактов.

## 6. Подготовка окружения

### macOS

```bash
python3 -m venv .venv

source .venv/bin/activate

python -m pip install -r requirements.txt

python -m pip install pytest pytest-qt pytest-cov
```

Запуск приложения:

```bash
PYTHONPATH=src python -m face3d
```

### Windows PowerShell

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt

python -m pip install pytest pytest-qt pytest-cov
```

Запуск приложения:

```powershell
$env:PYTHONPATH = "src"

python -m face3d
```

Если requirements.txt содержит платформозависимые
пакеты, необходимо подготовить совместимый набор
зависимостей для соответствующей платформы.

## 7. Текущие реализации API

В проекте используются:

```text
face3d/ui/mocks/
├── apis.py
└── record_storage.py
```

Доступные реализации:

| Интерфейс | Mock-реализация |
|---|---|
| GenerationApi | MockGenerationApi |
| HistoryApi | MockHistoryApi |
| SettingsApi | MockSettingsApi |
| PreviewApi | MockPreviewApi |
| ExportApi | MockExportApi |
| UiStateApi | MockUiStateApi |

Mock API используются для независимой разработки
пользовательского интерфейса.

Не следует превращать Mock API в реальные реализации
путём добавления в них ML-кода.

Реальные реализации должны существовать отдельно.

## 8. Рекомендуемое расположение Real API

Предлагаемая структура:

```text
src/face3d/
├── application/
│   ├── api/
│   ├── dto/
│   └── services/
│       ├── __init__.py
│       ├── generation_service.py
│       ├── history_service.py
│       ├── settings_service.py
│       ├── preview_service.py
│       ├── export_service.py
│       └── ui_state_service.py
└── infrastructure/
    ├── ml/
    ├── persistence/
    ├── preprocessing/
    ├── export/
    └── preview/
```

Это рекомендуемая структура, а не обязательный
существующий набор файлов.

Разработчик может предложить другую организацию,
если сохраняются архитектурные границы.

## 9. Реализация Generation API

Generation API является основной точкой подключения
реальной реконструкции.

Реализация должна предоставить методы:

```text
add_photos
remove_photo
crop_photo
start_generation
```

Метод start_generation получает GenerationRequestDto
и необязательный threading.Event.

Рекомендуемая последовательность выполнения:

1. Проверка токена отмены.
2. Валидация входных данных.
3. Преобразование источников изображений.
4. Подготовка изображений.
5. Преобразование параметров в доменную конфигурацию.
6. Выполнение реконструкции.
7. Подготовка артефактов результата.
8. Проверка отмены перед фиксацией результата.
9. Сохранение результата и записи истории.
10. Формирование GenerationResultDto.

### 9.1. Схема реализации

```text
GenerationRequestDto
        |
        v
GenerationService
        |
        v
Image Preprocessor
        |
        v
ReconstructionConfig
        |
        v
FaceReconstructionInterface
        |
        v
ReconstructionResult
        |
        v
Result Storage / JobRepository
        |
        v
GenerationResultDto
```

Конкретные методы подготовки изображений и сохранения
результата определяются разработчиком.

### 9.2. Работа с доменными интерфейсами

Основные доменные интерфейсы расположены в:

```text
face3d/domain/contracts.py
```

Среди них:

- FaceDepthModelInterface;
- FaceMeshReconstructorInterface;
- FaceReconstructionInterface;
- JobRepository;
- MeshViewer;
- MeshExporter.

Application Service должен использовать доменные
интерфейсы вместо прямой зависимости от конкретной модели,
базы данных или ML-фреймворка.

### 9.3. Преобразование параметров

GenerationRequestDto содержит параметры в виде
GenerationParameterDto.

Реализация должна самостоятельно преобразовывать
эти параметры в ReconstructionConfig или другую
согласованную конфигурацию.

Пример получения параметров:

```python
parameters = {
    parameter.key: parameter.value
    for parameter in request.parameters
}
```

Ключи тестовых настроек MockSettingsApi не являются
обязательными параметрами реальной модели.

Реальные параметры должны быть согласованы
между Settings API и Generation API.

### 9.4. Несколько фотографий

Application API поддерживает передачу нескольких фотографий.

Текущий FaceReconstructionInterface принимает
одно изображение.

До реализации необходимо определить стратегию:

- выбор одного изображения;
- независимая реконструкция каждого изображения;
- объединение нескольких результатов;
- использование multi-view модели.

Нельзя молча игнорировать дополнительные фотографии.

Если реализация поддерживает только одно изображение,
это ограничение должно быть явно согласовано
и корректно отражено в пользовательском сценарии.

## 10. Многопоточность

Создавать отдельный поток для обычного вызова
start_generation не требуется.

UI уже предоставляет QtGenerationExecutor.

```text
GUI Thread                  Worker Thread
----------                  -------------

Presenter
    |
Executor -----------------> GenerationWorker
                                  |
                                  v
                            GenerationApi
                                  |
                                  v
                            Reconstruction
                                  |
Callback <------------------ Result DTO
```

Реализация Generation API должна выполнять работу
синхронно относительно вызвавшего её рабочего потока.

При этом она может использовать внутренний параллелизм
ML-библиотек.

Реализация не должна обращаться к объектам QML.

## 11. Поддержка отмены

Для каждой операции Executor создаёт отдельный Event.

Пример проверки отмены:

```python
if cancel is not None and cancel.is_set():
    return GenerationResultDto(
        status=JobStatus.CANCELLED,
        info_text="Реконструкция отменена.",
    )
```

При использовании доменных интерфейсов токен необходимо
передавать в поддерживающие отмену методы.

Например:

```python
result = reconstructor.reconstruct(
    image,
    config,
    cancel=cancel,
)
```

Доменное исключение CancelledError рекомендуется
преобразовывать в GenerationResultDto со статусом CANCELLED
на уровне Application Service.

Необходимо обеспечить очистку временных ресурсов
при отмене операции.

Запрещается:

- принудительно завершать QThread;
- использовать глобальный флаг отмены;
- сбрасывать полученный Event;
- считать любую ошибку отменой только потому,
  что токен установлен.

Если результат уже окончательно сохранён,
запоздалая отмена не должна изменять фактический итог.

## 12. Реализация History API

Generation API и History API должны использовать
общее логическое хранилище.

Пример:

```text
GenerationService ----+
                      |
                      v
                Result Repository
                      ^
                      |
HistoryService -------+
```

Хранилище может быть реализовано через:

- SQLite;
- файловую систему;
- JSON;
- удалённую базу данных;
- другой подходящий механизм.

Реализация должна обеспечивать:

- уникальные идентификаторы;
- получение записи по идентификатору;
- получение списка записей;
- фильтрацию;
- сортировку;
- удаление;
- потокобезопасность;
- согласованность метаданных и файлов.

Доменный JobRepository может использоваться
как часть реализации хранилища.

Преобразование ReconstructionJob в HistoryRecordDto
выполняется прикладным сервисом.

## 13. Реализация Settings API

Settings API определяет настройки,
доступные пользователю.

Пример реальной конфигурации:

```python
settings = [
    SwitchSettingDto(
        key="smooth_mesh",
        title="Сглаживание сетки",
        value=True,
    ),
    SliderSettingDto(
        key="mesh_density",
        title="Плотность сетки",
        value=50.0,
        minimum=10.0,
        maximum=100.0,
    ),
    ComboSettingDto(
        key="quality",
        title="Качество реконструкции",
        options=(
            ComboOptionDto(
                value="fast",
                title="Быстро",
            ),
            ComboOptionDto(
                value="high",
                title="Высокое качество",
            ),
        ),
        value="high",
    ),
]
```

Приведённые ключи являются примерами,
а не обязательными параметрами модели.

UI автоматически формирует поддерживаемые
элементы управления из DTO.

Добавление настройки существующего типа обычно
не требует изменения QML.

Добавление нового типа элемента управления требует
расширения DTO, Mapper и пользовательского интерфейса.

## 14. Реализация Preview API

Preview API предоставляет возможность просмотра
фотографии или результата реконструкции.

Возможные реализации:

- системный просмотр изображений;
- отдельное окно просмотра 3D-модели;
- инфраструктурный MeshViewer;
- внешний viewer.

Необходимо учитывать требования GUI-потока
используемой библиотеки визуализации.

Application API не должен зависеть от QML.

Конкретный GUI viewer может находиться в инфраструктурном
адаптере, которому передаются необходимые зависимости.

Если загрузка модели занимает длительное время,
следует согласовать отдельный асинхронный сценарий.

## 15. Реализация Export API

Export API отвечает за создание экспортируемого файла.

Рекомендуемая последовательность:

1. Проверить статус записи.
2. Получить сохранённую модель.
3. Проверить доступность исходных артефактов.
4. Определить путь назначения.
5. Выполнить экспорт через MeshExporter.
6. Проверить успешность создания файла.
7. Вернуть ExportResultDto.

Пример успешного результата:

```python
ExportResultDto(
    record_id=record.id,
    path=str(target_path),
    status=ExportStatus.SUCCESS,
    info_text="Экспорт завершён.",
)
```

Пример ошибки:

```python
ExportResultDto(
    record_id=record.id,
    path=None,
    status=ExportStatus.ERROR,
    error_code="EXPORT_FAILED",
    info_text="Не удалось экспортировать модель.",
)
```

Реальная реализация не должна возвращать SUCCESS,
если файл не был создан.

При ошибке необходимо избегать сохранения
повреждённых или частично записанных файлов.

## 16. Реализация UI State API

UI State API отвечает за сохранение состояния
между запусками приложения.

Возможные механизмы:

- JSON;
- SQLite;
- платформенное хранилище настроек;
- другой локальный механизм.

При использовании JSON необходимо явно преобразовывать:

- UiRoute в строковое значение;
- tuple в сериализуемый список;
- отсутствующие значения в null.

При загрузке выполняется обратное преобразование
в UiStateDto.

Рекомендуется предусмотреть:

- отсутствие файла при первом запуске;
- повреждение файла;
- изменение формата данных;
- атомарное сохранение;
- восстановление значений по умолчанию.

## 17. Подключение реализаций через Container

Container расположен в:

```text
face3d/composition/container.py
```

Он содержит шесть зависимостей:

```python
@dataclass(frozen=True)
class Container:
    generation_api: GenerationApi
    settings_api: SettingsApi
    history_api: HistoryApi
    preview_api: PreviewApi
    export_api: ExportApi
    ui_state_api: UiStateApi
```

Presenter получает необходимые интерфейсы
через конструктор.

Presenter не должен самостоятельно создавать
конкретные реализации API.

### 17.1. Mock Container

Текущая фабрика:

```python
build_mock_container(
    force_error=False,
    generation_delay=3.0,
    seed_history=True,
)
```

Она создаёт Mock API и общее хранилище истории.

### 17.2. Real Container

После реализации прикладных сервисов необходимо
добавить фабрику build_real_container.

Концептуальный пример:

```python
def build_real_container() -> Container:
    repository = create_result_repository()

    reconstructor = create_reconstructor()

    generation_api = GenerationService(
        reconstructor=reconstructor,
        repository=repository,
    )

    history_api = HistoryService(
        repository=repository,
    )

    return Container(
        generation_api=generation_api,
        history_api=history_api,
        settings_api=create_settings_service(),
        preview_api=create_preview_service(),
        export_api=create_export_service(),
        ui_state_api=create_ui_state_service(),
    )
```

Этот пример является архитектурным шаблоном.

Указанные фабрики и классы необходимо реализовать.
Они не являются готовыми компонентами текущего проекта.

Особенно важно, чтобы GenerationService и HistoryService
получали согласованное хранилище результатов.

## 18. Переключение Mock / Real

Текущая точка входа приложения:

```text
src/face3d/__main__.py
```

На данный момент приложение использует:

```python
container = build_mock_container(
    force_error=False,
    generation_delay=3.0,
    seed_history=True,
)
```

После реализации Real Container можно использовать:

```python
container = build_real_container()
```

Остальная логика создания Presenter, View,
Adapter и Executor должна сохраняться,
если контракты не изменились.

В дальнейшем рекомендуется добавить выбор режима
через конфигурацию или переменную окружения.

Например:

```python
mode = os.getenv("FACE3D_MODE", "mock")

if mode == "mock":
    container = build_mock_container()

elif mode == "real":
    container = build_real_container()

else:
    raise ValueError(
        f"Unsupported FACE3D_MODE: {mode}"
    )
```

Это предлагаемый механизм переключения.

В текущей версии он ещё не реализован.

## 19. Частичная интеграция

Необязательно одновременно реализовывать все шесть API.

Допускается постепенная замена компонентов.

Рекомендуемый порядок:

1. Settings API.
2. Общее хранилище результатов.
3. Generation API и History API.
4. Export API.
5. Preview API.
6. UI State API.

Generation API и History API необходимо подключать
с учётом их общего хранилища.

Settings API и Generation API должны использовать
согласованный набор параметров.

Не следует смешивать Mock и Real компоненты,
если их данные и зависимости несовместимы.

## 20. Тестирование

Структура тестов:

```text
tests/
├── unit/
├── integration/
└── contracts/
```

### 20.1. Unit-тесты

Проверяют отдельные компоненты:

- DTO;
- Mapper;
- Presenter;
- Store;
- Mock API;
- другие изолированные компоненты.

Запуск:

```bash
python -m pytest tests/unit -v
```

### 20.2. Integration-тесты

Проверяют взаимодействие компонентов.

В частности:

- выполнение реконструкции в отдельном потоке;
- отзывчивость цикла событий Qt;
- возврат callbacks в главный поток;
- отмену;
- независимость токенов отмены;
- завершение рабочего потока;
- повторный запуск;
- обработку исключений.

Запуск:

```bash
python -m pytest tests/integration -v
```

### 20.3. Contract-тесты

Проверяют соблюдение соглашений Application API.

Расположение:

```text
tests/contracts/
├── conftest.py
├── test_generation_api.py
├── test_history_api.py
├── test_settings_api.py
├── test_preview_api.py
├── test_export_api.py
└── test_ui_state_api.py
```

Запуск:

```bash
python -m pytest tests/contracts -v
```

## 21. Подключение Real API к контрактным тестам

Фабрики тестируемых реализаций регистрируются в:

```text
tests/contracts/conftest.py
```

Текущая конфигурация:

```python
CONTAINER_FACTORIES = {
    "mock": create_mock_container,
}
```

После реализации тестового Real Container:

```python
CONTAINER_FACTORIES = {
    "mock": create_mock_container,
    "real": create_real_test_container,
}
```

Pytest выполнит применимые тесты для каждой фабрики.

### 21.1. Требования к тестовому Real Container

Тестовая реализация должна использовать:

- изолированное хранилище;
- временные директории;
- контролируемые настройки;
- доступную тестовую модель;
- подходящие фотографии;
- неинтерактивный backend предпросмотра.

Тесты не должны изменять пользовательские данные
или рабочую базу приложения.

Тестовая фабрика должна обеспечивать освобождение
ресурсов после завершения тестов.

При необходимости fixture следует расширить
механизмом setup/teardown.

### 21.2. Тестовые фотографии

Текущие контрактные тесты используют синтетические
изображения, созданные через Pillow.

Они подходят для Mock API, но не гарантируют
успешную работу реальной модели лица.

Для Real API необходимо подготовить отдельные
валидные тестовые изображения с разрешённым использованием.

Также потребуется адаптировать fixture для создания
дополнительных источников изображений.

### 21.3. Дополнительные тесты Real API

Общие контрактные тесты не проверяют:

- качество 3D-реконструкции;
- геометрическую корректность модели;
- корректность содержимого OBJ;
- фактическое создание файла при успешном экспорте;
- долговременное сохранение истории;
- восстановление состояния после перезапуска;
- ошибки загрузки модели;
- производительность;
- использование памяти;
- устойчивость при недоступности удалённого backend.

Для этих сценариев необходимо добавить
специализированные тесты реальных реализаций.

## 22. Запуск всех тестов

```bash
python -m pytest -v
```

Отчёт покрытия:

```bash
python -m pytest \
    --cov=face3d \
    --cov-report=term-missing \
    --cov-report=html
```

Запуск без графического дисплея на macOS:

```bash
QT_QPA_PLATFORM=offscreen python -m pytest -v
```

Windows PowerShell:

```powershell
$env:QT_QPA_PLATFORM = "offscreen"

python -m pytest -v
```

## 23. Правила разработки

Рекомендуется:

- использовать абсолютные импорты;
- добавлять аннотации типов;
- соблюдать существующие Protocol;
- использовать неизменяемые DTO;
- избегать глобального изменяемого состояния;
- использовать Dependency Injection;
- писать тесты для новых компонентов;
- сохранять совместимость с macOS и Windows;
- использовать pathlib для файловых путей;
- документировать архитектурные решения.

Не рекомендуется:

- импортировать Presenter в Application Service;
- импортировать Mock API в Real API;
- создавать зависимости внутри Presenter;
- передавать QML-словари в доменный слой;
- размещать ML-алгоритмы в GenerationWorker;
- изменять DTO без согласования;
- отключать падающие тесты вместо исправления причины.

## 24. Работа с Git

Рекомендуется использовать отдельные feature-ветки.

Примеры:

```text
feature/real-generation-api
feature/real-history-api
feature/ml-reconstruction
feature/obj-export
feature/model-preview
feature/persistent-ui-state
```

Примеры сообщений коммитов:

```text
feat: implement real generation service
feat: add persistent reconstruction repository
feat: implement OBJ export
test: add real API contract tests
fix: handle reconstruction cancellation
docs: update application API contracts
```

Изменения публичных контрактов должны проходить
совместное ревью.

## 25. Definition of Done

Реализация API считается готовой к интеграции, если:

- реализованы все методы соответствующего Protocol;
- соблюдаются типы аргументов и результатов;
- соблюдаются правила обработки ошибок;
- реализованы необходимые проверки входных данных;
- соблюдается контракт отмены;
- отсутствует зависимость от Presenter и QML;
- обеспечена согласованность общих ресурсов;
- проходят применимые контрактные тесты;
- проходят специализированные тесты реализации;
- отсутствуют регрессии существующих тестов;
- приложение запускается с новой реализацией;
- документация соответствует фактическому поведению.

Для полной готовности к выпуску дополнительно
необходимо проверить целевые платформы,
производительность и пользовательские сценарии.

## 26. Контрольная точка проекта

На момент завершения рефакторинга подготовлены:

- типизированные Application API;
- неизменяемые DTO;
- Dependency Injection;
- Mock API;
- UI Mapper;
- асинхронный Executor;
- механизм кооперативной отмены;
- Unit-тесты;
- Integration-тесты;
- Contract-тесты.

По результатам локального запуска разработчика
все 214 тестов успешно пройдены.

Из них 87 являются контрактными тестами.

Этот результат относится к текущим реализациям
и не является подтверждением готовности
будущей реальной ML-реконструкции.