from fastapi.testclient import TestClient


def test_serves_web_interface(client: TestClient) -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert "SpecScope" in response.text
    assert 'id="classify-button"' in response.text
    assert response.headers["content-type"].startswith("text/html")


def test_serves_web_assets(client: TestClient) -> None:
    response = client.get("/static/app.js")

    assert response.status_code == 200
    assert "api/v1/classification/text" in response.text
    assert response.headers["content-type"].startswith("text/javascript")


def test_health_reports_loaded_model(client: TestClient) -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "modelReady": True}


def test_classifies_text(client: TestClient) -> None:
    response = client.post(
        "/api/v1/classification/text",
        json={"text": "Нужно провести SEO аудит и запустить рекламную кампанию"},
    )

    assert response.status_code == 200
    assert response.json()["category"] == "Маркетинг"


def test_classifies_uploaded_text_file(client: TestClient) -> None:
    response = client.post(
        "/api/v1/classification/file",
        files={"file": ("task.md", "Создать макеты интерфейса в Figma", "text/markdown")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["category"] == "Дизайн"
    assert body["filename"] == "task.md"
    assert body["extracted_characters"] > 0


def test_rejects_unsupported_file(client: TestClient) -> None:
    response = client.post(
        "/api/v1/classification/file",
        files={"file": ("task.xlsx", b"not a spreadsheet", "application/octet-stream")},
    )

    assert response.status_code == 415


def test_validates_short_text(client: TestClient) -> None:
    response = client.post("/api/v1/classification/text", json={"text": "x"})

    assert response.status_code == 422
