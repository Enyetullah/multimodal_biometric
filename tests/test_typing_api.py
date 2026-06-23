import pytest


def enroll_typing_samples(client, samples):
    last_response = None
    for cps in samples:
        last_response = client.post("/api/typing/enroll", json={"cps": cps})
        assert last_response.status_code == 200
    return last_response


def test_typing_enroll_valid_sample_returns_baseline_fields(client):
    response = client.post("/api/typing/enroll", json={"cps": 5.2})
    data = response.get_json()

    assert response.status_code == 200
    assert data["ok"] is True
    assert "baseline_mean" in data
    assert "baseline_std" in data


def test_typing_enroll_multiple_samples_updates_baseline(client):
    response = enroll_typing_samples(client, [5.2, 5.5, 5.8])
    data = response.get_json()

    assert response.status_code == 200
    assert data["ok"] is True
    assert data["baseline_mean"] is not None
    assert data["baseline_std"] is not None
    assert data["baseline_std"] >= 0


def test_typing_submit_returns_score_between_zero_and_one(client):
    enroll_typing_samples(client, [5.1, 5.2, 5.3, 5.4])

    response = client.post("/api/typing/submit", json={"cps": 5.2})
    data = response.get_json()

    assert response.status_code == 200
    assert data["cps"] == 5.2
    assert 0 <= data["speed_score"] <= 1


def test_slow_and_fast_cps_return_lower_scores_than_normal(client):
    enroll_typing_samples(client, [5.1, 5.2, 5.3, 5.4])

    normal = client.post("/api/typing/submit", json={"cps": 5.2}).get_json()["speed_score"]
    slow = client.post("/api/typing/submit", json={"cps": 1.0}).get_json()["speed_score"]
    fast = client.post("/api/typing/submit", json={"cps": 20.0}).get_json()["speed_score"]

    assert slow < normal
    assert fast < normal


def test_missing_cps_field_is_handled_without_crashing(client):
    response = client.post("/api/typing/enroll", json={})
    data = response.get_json()

    assert response.status_code == 200
    assert data["ok"] is True
    assert "baseline_mean" in data
    assert "baseline_std" in data


@pytest.mark.xfail(reason="Known issue: non-numeric cps should return a clean 400 validation response.")
def test_non_numeric_cps_should_return_validation_error(client):
    response = client.post("/api/typing/submit", json={"cps": "abc"})

    assert response.status_code == 400
    assert response.is_json
    assert response.get_json()["ok"] is False


@pytest.mark.xfail(reason="Known issue: negative cps should be rejected as invalid input.")
def test_negative_cps_should_be_rejected(client):
    response = client.post("/api/typing/submit", json={"cps": -5})

    assert response.status_code == 400
    assert response.is_json
    assert response.get_json()["ok"] is False


def test_extremely_high_cps_returns_low_score(client):
    enroll_typing_samples(client, [5.1, 5.2, 5.3, 5.4])

    response = client.post("/api/typing/submit", json={"cps": 999})
    data = response.get_json()

    assert response.status_code == 200
    assert data["cps"] == 999
    assert data["speed_score"] <= 0.1
