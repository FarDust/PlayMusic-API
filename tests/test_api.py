"""The routes against a MongoDB on localhost:27017, in a database made for the run."""

import json
from pathlib import Path
from uuid import uuid4

import pytest
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError

from playmusic import app, db

DATA = Path(__file__).parents[1] / "test_database"


def load(name):
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def database():
    client = MongoClient(db.SERVER, db.PORT, serverSelectionTimeoutMS=1000)
    try:
        client.admin.command("ping")
    except ServerSelectionTimeoutError:
        pytest.skip("needs MongoDB on localhost:27017")
    name = f"playmusic_test_{uuid4().hex}"
    messages = [{"_id": i, **m} for i, m in enumerate(load("messages"))]
    users = [{"_id": u.pop("id"), **u} for u in load("users")]
    client[name].messages.insert_many(messages)
    client[name].users.insert_many(users)
    client[name].messages.create_index({"message": "text"})
    yield name
    client.drop_database(name)
    client.close()


@pytest.fixture
def api(database, monkeypatch):
    monkeypatch.setattr(db, "DATABASE", database)
    return app.test_client()


def search(api, must=(), maybe=(), never=()):
    body = {"obligatorias": must, "quizas": maybe, "no_pueden": never}
    reply = api.post("/mensajes", json=body)
    assert reply.status_code == 200
    return reply.get_json()


def test_pages_render_without_a_database():
    client = app.test_client()
    assert client.get("/").status_code == 200
    assert client.get("/api/x").status_code == 200
    missing = client.get("/nope")
    assert (missing.status_code, missing.get_json()["error"]) == (404, 404)
    assert missing.headers["Access-Control-Allow-Origin"] == "*"


def test_message_by_id(api):
    (found,) = api.get("/mensajes?id=0").get_json()["entities"]
    assert found == {"_id": 0, **load("messages")[0]}


def test_artist_with_their_messages(api):
    found = api.get("/artista/1").get_json()
    assert [u["name"] for u in found["informacion"]] == ["James Hetfield"]
    sent = [m for m in load("messages") if m["sender"] == 1]
    assert len(found["mensajes"]) == len(sent) > 0


def test_messages_between_two_artists(api):
    found = api.get("/artista?id1=1&id2=36").get_json()["mensajes"]
    assert found
    assert all({m["sender"], m["receptant"]} == {1, 36} for m in found)


def test_text_search_filters_messages(api):
    every = search(api, maybe=["reggaetton"])["mensajes"]
    phrase = search(api, must=["Te cuento que"], maybe=["reggaetton"])["mensajes"]
    without = search(api, maybe=["reggaetton"], never=["salu3"])["mensajes"]
    assert 0 < len(phrase) < len(load("messages"))
    assert all("Te cuento que" in m["message"] for m in phrase)
    assert all("salu3" not in m["message"] for m in without)
    assert len(without) < len(every)


def test_search_text_is_data_and_not_code(api, tmp_path):
    marker = tmp_path / "executed"
    text = f'x"}}}}) and open({str(marker)!r}, "w") and ({{"a": {{"b": "'
    assert "mensajes" in search(api, maybe=[text])
    assert not marker.exists()
