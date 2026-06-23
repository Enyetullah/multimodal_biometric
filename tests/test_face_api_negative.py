def test_face_enroll_missing_image_rejected(client):
    response = client.post("/api/face/enroll", json={})
    data = response.get_json()

    assert response.status_code == 400
    assert data["ok"] is False
    assert "No image data" in data["message"]


def test_face_enroll_invalid_image_value_rejected_safely(client, app_module, monkeypatch):
    monkeypatch.setattr(
        app_module,
        "enroll_face_sample",
        lambda user_id, image_data_url: (False, "Invalid image data"),
    )

    response = client.post("/api/face/enroll", json={"image": "abc"})
    data = response.get_json()

    assert response.status_code == 200
    assert data["ok"] is False
    assert "message" in data


def test_face_score_missing_image_data_rejected(client):
    response = client.post("/api/face/score", json={})
    data = response.get_json()

    assert response.status_code == 400
    assert data["ok"] is False
    assert "Missing or invalid image_data" in data["message"]


def test_face_score_invalid_non_base64_data_rejected(client):
    response = client.post("/api/face/score", json={"image_data": "abc"})
    data = response.get_json()

    assert response.status_code == 400
    assert data["ok"] is False
    assert "Missing or invalid image_data" in data["message"]


def test_face_baseline_returns_json_response(client):
    response = client.get("/api/face/baseline")
    data = response.get_json()

    assert response.status_code == 200
    assert data["ok"] is True
    assert "baseline" in data
    assert isinstance(data["baseline"], dict)


def test_face_motion_empty_frames_rejected(client):
    response = client.post("/api/face/score-motion", json={"frames": []})
    data = response.get_json()

    assert response.status_code == 400
    assert data["ok"] is False
    assert "Need at least 2 frames" in data["message"]


def test_face_motion_one_frame_rejected(client):
    response = client.post("/api/face/score-motion", json={"frames": ["data:image/png;base64,fake"]})
    data = response.get_json()

    assert response.status_code == 400
    assert data["ok"] is False
    assert "Need at least 2 frames" in data["message"]


def test_face_fallback_returns_expected_response(client):
    response = client.post("/api/face/fallback")
    data = response.get_json()

    assert response.status_code == 200
    assert data["ok"] is True
    assert data["fallback"] is True
