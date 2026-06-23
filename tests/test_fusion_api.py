def enroll_typing_samples(client, samples):
    for cps in samples:
        response = client.post("/api/typing/enroll", json={"cps": cps})
        assert response.status_code == 200


def assert_fusion_response(response):
    data = response.get_json()

    assert response.status_code == 200
    assert "decision_score" in data
    assert "allowed" in data
    assert "needs_step_up" in data
    assert isinstance(data["allowed"], bool)
    assert isinstance(data["needs_step_up"], bool)
    assert 0 <= data["decision_score"] <= 1


def test_fuse_returns_json_with_default_session_values(client):
    response = client.post("/api/fuse")
    assert_fusion_response(response)


def test_fuse_after_typing_submit_returns_json_decision(client):
    enroll_typing_samples(client, [5.1, 5.2, 5.3, 5.4])
    typing_response = client.post("/api/typing/submit", json={"cps": 5.2})
    assert typing_response.status_code == 200

    response = client.post("/api/fuse")
    assert_fusion_response(response)


def test_fuse_after_face_fallback_and_typing_returns_json_decision(client):
    fallback_response = client.post("/api/face/fallback")
    assert fallback_response.status_code == 200

    enroll_typing_samples(client, [5.1, 5.2, 5.3, 5.4])
    typing_response = client.post("/api/typing/submit", json={"cps": 5.2})
    assert typing_response.status_code == 200

    response = client.post("/api/fuse")
    assert_fusion_response(response)


def test_fuse_writes_auth_log_entry(client, app_module):
    response = client.post("/api/fuse")
    assert response.status_code == 200

    conn = app_module.get_db()
    row = conn.execute("SELECT * FROM auth_logs ORDER BY id DESC LIMIT 1").fetchone()
    conn.close()

    assert row is not None
    assert row["decision"] is not None
    assert row["allowed"] in (0, 1)
    assert row["step_up"] in (0, 1)
