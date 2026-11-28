from tests.conftest import register_and_login


def make(client, headers, **overrides):
    body = {"company": "Shopify", "role": "Backend Intern", **overrides}
    r = client.post("/applications", json=body, headers=headers)
    assert r.status_code == 201
    return r.json()


def test_create_and_get(client, auth_headers):
    created = make(client, auth_headers)
    r = client.get(f"/applications/{created['id']}", headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["company"] == "Shopify"
    assert r.json()["status"] == "applied"


def test_update_status(client, auth_headers):
    created = make(client, auth_headers)
    r = client.patch(f"/applications/{created['id']}", json={"status": "interview"}, headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["status"] == "interview"


def test_delete(client, auth_headers):
    created = make(client, auth_headers)
    assert client.delete(f"/applications/{created['id']}", headers=auth_headers).status_code == 204
    assert client.get(f"/applications/{created['id']}", headers=auth_headers).status_code == 404


def test_filter_by_status_and_search(client, auth_headers):
    make(client, auth_headers, company="Shopify")
    make(client, auth_headers, company="Google", status="interview")

    r = client.get("/applications", params={"status": "interview"}, headers=auth_headers)
    assert r.json()["total"] == 1
    assert r.json()["items"][0]["company"] == "Google"

    r = client.get("/applications", params={"search": "shop"}, headers=auth_headers)
    assert r.json()["total"] == 1
    assert r.json()["items"][0]["company"] == "Shopify"


def test_pagination(client, auth_headers):
    for i in range(5):
        make(client, auth_headers, company=f"Company{i}")
    r = client.get("/applications", params={"page": 2, "page_size": 2}, headers=auth_headers)
    assert r.json()["total"] == 5
    assert len(r.json()["items"]) == 2


def test_users_cannot_access_each_others_data(client, auth_headers):
    created = make(client, auth_headers)
    other = register_and_login(client, email="other@example.com")
    assert client.get(f"/applications/{created['id']}", headers=other).status_code == 404
    assert client.get("/applications", headers=other).json()["total"] == 0


def test_stats(client, auth_headers):
    make(client, auth_headers)
    make(client, auth_headers, status="interview")
    make(client, auth_headers, status="rejected")
    r = client.get("/applications/stats/summary", headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["total"] == 3
    assert r.json()["by_status"]["interview"] == 1
    assert r.json()["response_rate"] == 0.67


def test_validation_error(client, auth_headers):
    r = client.post("/applications", json={"company": ""}, headers=auth_headers)
    assert r.status_code == 422