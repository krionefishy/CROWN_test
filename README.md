# Crown TZ Classifier

Локальный ML-сервис для классификации входящих технических заданий по пяти
направлениям. Поддерживает обычный текст и документы `.txt`, `.md`, `.docx`,
`.pdf`.

## Возможности

- word + character TF-IDF и Logistic Regression;
- воспроизводимое обучение и стратифицированная кросс-валидация;
- классификация одного текста, batch-запросов и документов;
- вероятности классов и ручная проверка при низкой уверенности;
- FastAPI/OpenAPI, тесты, Docker и GitHub Actions;
- версионированный артефакт модели и отчет с метриками.

## Быстрый запуск

Требуются Python 3.12+ и [uv](https://docs.astral.sh/uv/).

```bash
make install
make train
make run
```

Документация API будет доступна по адресу `http://localhost:8000/docs`.

Запуск в контейнере:

```bash
docker compose up --build
```

## API

Классификация текста:

```bash
curl -X POST http://localhost:8000/api/v1/classify \
  -H 'Content-Type: application/json' \
  -d '{"text":"Разработать приложение доставки для Android и iOS"}'
```

Классификация файла:

```bash
curl -X POST http://localhost:8000/api/v1/classify/file \
  -F 'file=@technical-specification.docx'
```

Другие маршруты:

- `POST /api/v1/classify/batch` — до 100 текстов;
- `GET /api/v1/model/info` — версия и параметры модели;
- `GET /health` — состояние приложения и модели.

Максимальный размер загружаемого файла по умолчанию — 10 MiB. PDF-сканы без
текстового слоя пока требуют предварительного OCR.

## Разработка

```bash
make test
make lint
make format
```

Подробное описание алгоритма и ограничений находится в
[`TASK_SOLUTION.md`](TASK_SOLUTION.md).

## Структура

```text
app/          API, извлечение документов и inference
training/     воспроизводимое обучение и оценка
data/raw/     размеченный учебный датасет
models/       локальный артефакт модели (не хранится в Git)
reports/      локальные метрики (не хранятся в Git)
tests/        unit- и API-тесты
```

## Лицензия

[MIT](LICENSE)

