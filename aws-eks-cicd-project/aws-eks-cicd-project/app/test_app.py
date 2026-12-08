from app import app

def test_health():
    r = app.test_client().get("/health")
    assert r.status_code == 200 and r.get_json()["status"] == "ok"

def test_add_and_list_task():
    c = app.test_client()
    assert c.post("/api/tasks", json={"title": "learn k8s"}).status_code == 201
    assert any(t["title"] == "learn k8s" for t in c.get("/api/tasks").get_json())

def test_empty_title_rejected():
    assert app.test_client().post("/api/tasks", json={"title": ""}).status_code == 400
