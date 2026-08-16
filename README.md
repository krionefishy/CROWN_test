# SpecScope

Классификатор технических заданий.

Локальный ML-сервис для классификации входящих технических заданий по пяти
направлениям. Поддерживает обычный текст и документы `.txt`, `.md`, `.docx`,
`.pdf`.

## Возможности

- word + character TF-IDF и Logistic Regression;
- воспроизводимое обучение и стратифицированная кросс-валидация;
- классификация одного текста, batch-запросов и документов;
- вероятности классов и ручная проверка при низкой уверенности;
- FastAPI/OpenAPI, автоматические тесты и Docker;
- адаптивный веб-интерфейс для текста и загрузки документов;
- версионированный артефакт модели и отчет с метриками.

## Результаты

Модель оценена стратифицированной пятикратной кросс-валидацией на
сбалансированной выборке из 200 уникальных примеров.

| Метрика | Значение |
| --- | ---: |
| Accuracy | **0.835** |
| Macro F1 | **0.834** |

| Категория | F1 |
| --- | ---: |
| Веб-разработка | 0.878 |
| Дизайн | 0.843 |
| Аналитика | 0.833 |
| Мобильное приложение | 0.821 |
| Маркетинг | 0.795 |

Это учебная оценка на синтетическом датасете, а не production-бенчмарк. Для
реального внедрения потребуется повторная проверка на обезличенных ТЗ компании.

## Быстрый запуск

Требуются Python 3.12+ и [uv](https://docs.astral.sh/uv/).

```bash
make install
make train
make run
```

Веб-интерфейс будет доступен по адресу `http://localhost:8000`, документация
API — по адресу `http://localhost:8000/docs`.

Запуск в контейнере:

```bash
docker compose up --build
```

## API

Классификация текста:

```bash
curl -X POST http://localhost:8000/api/v1/classification/text \
  -H 'Content-Type: application/json' \
  -d '{"text":"Разработать приложение доставки для Android и iOS"}'
```

Классификация файла:

```bash
curl -X POST http://localhost:8000/api/v1/classification/file \
  -F 'file=@technical-specification.docx'
```

Другие маршруты:

- `POST /api/v1/classification/batch` — до 100 текстов;
- `GET /api/v1/classification/model` — версия и параметры модели;
- `GET /api/v1/health` — состояние приложения и модели.

Максимальный размер загружаемого файла по умолчанию — 10 MiB. PDF-сканы без
текстового слоя пока требуют предварительного OCR.

## Данные и артефакты

- `data/raw/requirements.csv` — версионируемый UTF-8 датасет из 200 примеров с
  колонками `text,label`, по 40 примеров на категорию;
- `models/classifier.joblib` — локальный артефакт обученной модели;
- `reports/metrics.json` — локальный отчет кросс-валидации.

Модель и отчет воспроизводимо создаются командой `make train` и не хранятся в
Git. Загруженные через API документы обрабатываются в памяти и не сохраняются.

## Разработка

```bash
make test
make lint
make format
```

Подробное описание алгоритма и ограничений находится в
[`TASK_SOLUTION.md`](TASK_SOLUTION.md).

## Архитектура

```mermaid
flowchart LR
    Client["Web UI / API client"] --> API["FastAPI controllers"]
    API --> UC["Classification use cases"]
    UC --> Ports["Domain ports"]
    Ports --> ML["TF-IDF + Logistic Regression"]
    Ports --> Extractors["TXT / MD / DOCX / PDF extractors"]
    DI["Dishka container"] -. dependencies .-> API
    Dataset["CSV dataset"] --> Training["Training pipeline"]
    Training --> Artifact["Versioned model artifact"]
    Artifact --> ML
```

Точка входа остается минимальной, HTTP-слой зависит от use cases, а бизнес-логика
не импортирует FastAPI и конкретные библиотеки извлечения документов. Подробные
решения и ограничения описаны в `TASK_SOLUTION.md`.

## Структура

```text
app/main.py                 минимальная точка входа
app/application.py          сборка FastAPI и DI-контейнера
app/api/                    общий router и обработчики ошибок
app/classification/api/     HTTP-контроллеры feature-модуля
app/classification/usecases/бизнес-сценарии
app/classification/         DTO, модели, порты и сервисы
app/web/                    HTTP-маршрут и статический веб-интерфейс
shared/settings/            конфигурация приложения
shared/di/providers/        Dishka providers
training/     воспроизводимое обучение и оценка
data/raw/     размеченный учебный датасет
models/       локальный артефакт модели (не хранится в Git)
reports/      локальные метрики (не хранятся в Git)
tests/        unit- и API-тесты
```

## Лицензия

[MIT](LICENSE)
