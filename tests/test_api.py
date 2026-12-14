def sample_item(name="Keyboard"):
    return {"name": name, "description": "Mechanical keyboard", "price": 79.9}


def test_create_and_get_item(client):
    created = client.post("/items", json=sample_item())
    assert created.status_code == 201
    item_id = created.json()["id"]
    fetched = client.get(f"/items/{item_id}")
    assert fetched.status_code == 200
    assert fetched.json()["name"] == "Keyboard"


def test_create_rejects_invalid_payload(client):
    assert client.post("/items", json={"name": "x", "price": -1}).status_code == 422


def test_get_missing_item_returns_404(client):
    assert client.get("/items/999").status_code == 404


def test_list_with_pagination(client):
    client.post("/items", json=sample_item("Mouse"))
    client.post("/items", json=sample_item("Monitor"))
    response = client.get("/items", params={"limit": 1, "offset": 1})
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Monitor"


def test_list_rejects_invalid_limit(client):
    assert client.get("/items", params={"limit": 0}).status_code == 422


def test_search_items(client):
    client.post("/items", json=sample_item("Gaming mouse"))
    response = client.get("/items/search", params={"q": "mouse"})
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_search_requires_query(client):
    assert client.get("/items/search", params={"q": ""}).status_code == 422


def test_update_item(client):
    item_id = client.post("/items", json=sample_item()).json()["id"]
    response = client.put(f"/items/{item_id}", json=sample_item("Updated keyboard"))
    assert response.status_code == 200
    assert response.json()["name"] == "Updated keyboard"


def test_update_missing_item_returns_404(client):
    assert client.put("/items/999", json=sample_item()).status_code == 404


def test_delete_item(client):
    item_id = client.post("/items", json=sample_item()).json()["id"]
    assert client.delete(f"/items/{item_id}").status_code == 204
    assert client.get(f"/items/{item_id}").status_code == 404


def test_delete_missing_item_returns_404(client):
    assert client.delete("/items/999").status_code == 404


def test_openapi_and_health(client):
    assert client.get("/openapi.json").status_code == 200
    assert client.get("/health").json() == {"status": "ok"}
