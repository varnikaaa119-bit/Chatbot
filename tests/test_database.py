import pytest

from app import database


@pytest.fixture
def isolated_database(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.sqlite3")
    database.init_db()
    return database


def test_conversation_and_message_lifecycle(isolated_database):
    db = isolated_database
    db.create_conversation("conversation-1", "owner-1")
    db.save_message("conversation-1", "user", "  Hello Anvi  ", request_id="request-1")
    db.save_message("conversation-1", "assistant", "Hello! How can I help?")

    conversation = db.get_conversation("conversation-1", "owner-1")
    messages = db.get_messages("conversation-1")

    assert conversation is not None
    assert conversation["title"] == "Hello Anvi"
    assert [message["role"] for message in messages] == ["user", "assistant"]
    assert messages[0]["request_id"] == "request-1"
    assert db.get_message_by_request_id("request-1")["content"] == "  Hello Anvi  "


def test_conversations_are_scoped_to_owner(isolated_database):
    db = isolated_database
    db.create_conversation("private-chat", "owner-a")

    assert db.get_conversation("private-chat", "owner-a") is not None
    assert db.get_conversation("private-chat", "owner-b") is None
    assert db.list_conversations("owner-b") == []


def test_delete_conversation_cascades_to_messages(isolated_database):
    db = isolated_database
    db.create_conversation("to-delete", "owner-a")
    db.save_message("to-delete", "user", "Remove me")

    assert db.delete_conversation("to-delete", "owner-a") is True
    assert db.get_conversation("to-delete", "owner-a") is None
    assert db.get_messages("to-delete") == []
