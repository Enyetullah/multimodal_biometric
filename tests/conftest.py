from pathlib import Path
import sys
import pytest
from werkzeug.security import generate_password_hash

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

class DummyFaceRecognizer:
    def _load_baseline_metrics(self, user_id):
        return {
            "brightness_mean": 120.0,
            "brightness_std": 10.0,
            "sharpness_mean": 55.0,
            "sharpness_std": 8.0,
        }


@pytest.fixture()
def app_module(tmp_path, monkeypatch):
    """Create an isolated test version of the Flask app.

    The application normally stores data in data/app.sqlite. These tests patch the
    database path so pytest uses a temporary SQLite database instead of the local
    development database.
    """
    import app as app_module

    test_data_dir = tmp_path / "data"
    test_model_dir = tmp_path / "models"
    test_data_dir.mkdir(exist_ok=True)
    test_model_dir.mkdir(exist_ok=True)

    monkeypatch.setattr(app_module, "DATA_DIR", test_data_dir)
    monkeypatch.setattr(app_module, "MODEL_DIR", test_model_dir)
    monkeypatch.setattr(app_module, "DB_PATH", test_data_dir / "test_app.sqlite")

    app_module.app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False,
        SECRET_KEY="pytest-secret-key",
        PROPAGATE_EXCEPTIONS=False,
    )

    app_module.init_db()
    app_module.init_logs_table()

    # Keep face negative tests independent from the real camera/face-recognition dependency.
    monkeypatch.setattr(app_module, "FACE_REC_AVAILABLE", True)
    monkeypatch.setattr(app_module, "face_recognizer", DummyFaceRecognizer())

    return app_module


@pytest.fixture()
def test_user_id(app_module):
    conn = app_module.get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (email, password_hash, display_name) VALUES (?, ?, ?)",
        ("pytest_user@example.com", generate_password_hash("Password123"), "Pytest User"),
    )
    user_id = cur.lastrowid
    conn.commit()
    conn.close()
    return user_id


@pytest.fixture()
def client(app_module, test_user_id):
    """Authenticated test client."""
    with app_module.app.test_client() as test_client:
        with test_client.session_transaction() as sess:
            sess["_user_id"] = str(test_user_id)
            sess["_fresh"] = True
            sess["pending_verification"] = False
            sess["needs_step_up"] = False
            sess["enable_face"] = True
            sess["enable_speed"] = True
            sess["ALPHA_FACE"] = 0.5
            sess["BETA_SPEED"] = 0.5
            sess["THRESHOLD"] = 0.6
        yield test_client


@pytest.fixture()
def anonymous_client(app_module):
    """Client without a logged-in session."""
    with app_module.app.test_client() as test_client:
        yield test_client
