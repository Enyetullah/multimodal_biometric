def test_protected_api_without_session_redirects_to_login(anonymous_client):
    response = anonymous_client.post(
        "/api/typing/enroll",
        json={"cps": 5.2},
        follow_redirects=False,
    )

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_protected_api_with_invalid_session_is_not_authenticated(anonymous_client):
    response = anonymous_client.post(
        "/api/typing/enroll",
        json={"cps": 5.2},
        headers={"Cookie": "session=fake-session-value"},
        follow_redirects=False,
    )

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_authenticated_client_can_access_protected_api(client):
    response = client.post("/api/typing/enroll", json={"cps": 5.2})
    data = response.get_json()

    assert response.status_code == 200
    assert data["ok"] is True
