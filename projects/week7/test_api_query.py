from fastapi.testclient import TestClient
from response_model import app

client = TestClient(app)
def test_no_filter():
    r = client.get("/cases")
    assert r.status_code == 200
    assert len(r.json()) == 8

def test_city_equal():
    r = client.get("/cases", params={"city": "杭州"})
    assert len(r.json()) == 4
    assert all(c['location'] == "杭州" for c in r.json())

def test_type_equal():
    r = client.get("/cases", params={"case_type": "文化"})
    assert len(r.json()) == 2
    assert all(c['case_type'] == "文化" for c in r.json())

def test_min_area_boundary():
    r = client.get("/cases", params={"min_area": 800})
    assert len(r.json()) == 3
    assert all(c['area'] >= 800 for c in r.json())

def test_keyword_contains():
    r = client.get("/cases", params={"keyword": "馆"})
    assert len(r.json()) == 3
    assert all("馆" in c['name'] for c in r.json())

def test_multi_condition():
    r = client.get("/cases", params={"city": "杭州", "case_type": "办公"})
    assert len(r.json()) == 1
    assert r.json()[0]['name'] == "杭州极简办公楼"

def test_fields_shaped_by_model():
    r = client.get("/cases")
    assert set(r.json()[0].keys()) == {"id", "name", "location", "case_type", "area"}

def test_not_found():
    r = client.get("/cases/99")
    assert r.status_code == 404
    assert "99" in r.json()['message']

def test_id_stable_across_filters():
    r = client.get("/cases")
    all_cases = {c["name"]: c["id"] for c in r.json()}
    filtered = client.get("/cases", params={"city": "杭州"}).json()
    for c in filtered:
        assert c["id"] == all_cases[c["name"]]

def test_create_returns_201_and_appears_in_list():
    r = client.post("/cases", json={"name": "测试案例", "location": "杭州", "case_type": "商业", "area": 100})
    assert r.status_code == 201
    ids = [c['id'] for c in client.get("/cases").json()]
    assert r.json()['id'] in ids

def test_delete_then_create_no_duplicate_id():
    client.delete("/cases/3")
    r = client.post("/cases", json={"name": "新案例", "location": "杭州","case_type": "商业"})
    ids = [c['id'] for c in client.get("/cases").json()]
    assert len(ids) == len(set(ids))

def test_export_is_csv():
    r = client.get("/cases/export")
    assert r.status_code == 200
    assert r.text.startswith("\ufeff")