import pytest
import app as task_app

@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(task_app, "DATABASE", tmp_path / "test.db")
    task_app.init_db()
    task_app.app.config.update(TESTING=True)
    with task_app.app.test_client() as client:
        yield client

def test_create_and_list(client):
    r=client.post("/api/tasks",json={"title":"Учебная задача","priority":"high"})
    assert r.status_code==201
    assert client.get("/api/tasks").json[0]["title"]=="Учебная задача"

def test_empty_title_rejected(client):
    assert client.post("/api/tasks",json={"title":" "}).status_code==400

def test_update_delete(client):
    item=client.post("/api/tasks",json={"title":"Удалить"}).json
    assert client.patch(f"/api/tasks/{item['id']}",json={"status":"done"}).json["status"]=="done"
    assert client.delete(f"/api/tasks/{item['id']}").status_code==200

def test_stats(client):
    client.post("/api/tasks",json={"title":"A"})
    client.post("/api/tasks",json={"title":"B","status":"done"})
    data=client.get("/api/stats").json
    assert data["total"]==2 and data["done"]==1
