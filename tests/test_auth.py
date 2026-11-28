def test_register_and_login(client):
    body = {"email": "a@example.com", "password": "password123"}
    r = client.post("/auth/register", json=body)
    assert r.status_code == 201
    assert "hashed_password" not in r.json()

    r = client.post("/auth/login", data={"username": body["email"], "password": body["password"]})
    assert r.status_code == 200
    assert r.json()["token_type"] == "bearer"


def test_duplicate_email_rejected(client):
    body = {"email": "a@example.com", "password": "password123"}
    client.post("/auth/register", json=body)
    assert client.post("/auth/register", json=body).status_code == 409


def test_wrong_password(client):
    client.post("/auth/register", json={"email": "a@example.com", "password": "password123"})
    r = client.post("/auth/login", data={"username": "a@example.com", "password": "wrongpass1"})
    assert r.status_code == 401


def test_short_password_rejected(client):
    r = client.post("/auth/register", json={"email": "a@example.com", "password": "short"})
    assert r.status_code == 422


def test_protected_route_requires_token(client):
    assert client.get("/applications").status_code == 401
