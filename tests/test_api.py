import pytest
from fastapi.testclient import TestClient

from app import database, main


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "validate_settings", lambda: None)
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "api-test.sqlite3")
    with TestClient(main.app) as test_client:
        yield test_client


def test_health_endpoint(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "application": "Anvi AI"}


def test_homepage_renders_anvi_interface(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "Anvi AI" in response.text
    assert 'id="chatForm"' in response.text


def test_conversation_lifecycle_is_session_scoped(client, monkeypatch):
    created = client.post("/api/conversations")
    assert created.status_code == 200
    conversation_id = created.json()["conversation_id"]

    renamed = client.patch(
        f"/api/conversations/{conversation_id}",
        json={"title": "Project notes"},
    )
    assert renamed.status_code == 200
    loaded = client.get(f"/api/conversations/{conversation_id}")
    assert loaded.status_code == 200
    assert loaded.json()["conversation"]["title"] == "Project notes"

    other_session = TestClient(main.app)
    try:
        assert other_session.get(f"/api/conversations/{conversation_id}").status_code == 404
    finally:
        other_session.close()

    deleted = client.delete(f"/api/conversations/{conversation_id}")
    assert deleted.status_code == 200
    assert client.get(f"/api/conversations/{conversation_id}").status_code == 404


def test_chat_endpoint_saves_user_and_assistant_messages(client, monkeypatch):
    async def fake_ai_response(history, user_message):
        assert user_message == "Hello Anvi"
        assert history == []
        return "Hello! How can I help?"

    monkeypatch.setattr(main, "get_ai_response", fake_ai_response)

    response = client.post(
        "/api/chat",
        json={"message": "  Hello Anvi  ", "request_id": "api-test-request-1"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["success"] is True
    assert payload["response"] == "Hello! How can I help?"

    conversation = client.get(f"/api/conversations/{payload['conversation_id']}")
    assert [item["role"] for item in conversation.json()["messages"]] == [
        "user",
        "assistant",
    ]


@pytest.mark.parametrize("message", ["", "   "])
def test_chat_rejects_empty_messages(client, message):
    response = client.post("/api/chat", json={"message": message})

    assert response.status_code == 422
