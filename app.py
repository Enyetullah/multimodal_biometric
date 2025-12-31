import os, json, time, math, secrets, sqlite3, pickle
from pathlib import Path
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, send_file
from flask_login import (
    LoginManager, login_user, login_required, current_user, logout_user, UserMixin
)
from werkzeug.security import generate_password_hash, check_password_hash
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, Length
from flask_wtf import FlaskForm
import numpy as np

import config

APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "data"
MODEL_DIR = APP_DIR / "models"
DB_PATH = DATA_DIR / "app.sqlite"

app = Flask(__name__, template_folder="templates", static_folder="static")
app.config.from_object("config")

login_manager = LoginManager(app)
login_manager.login_view = "login"

################################################################################
# Custom Decorator for Biometric Verification
################################################################################
def require_verified(f):
    """Decorator to ensure user has passed biometric verification."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for('login'))
        if session.get("pending_verification", False):
            flash("Please complete biometric verification first.", "warning")
            return redirect(url_for('fusion_gate'))
        return f(*args, **kwargs)
    return decorated_function

################################################################################
# Database helpers
################################################################################
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    DATA_DIR.mkdir(exist_ok=True)
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        '''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            display_name TEXT NOT NULL
        )'''
    )
    cur.execute(
        '''CREATE TABLE IF NOT EXISTS otps (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            code TEXT NOT NULL,
            expires_at REAL NOT NULL,
            consumed INTEGER DEFAULT 0,
            created_at REAL NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )'''
    )
    cur.execute(
        '''CREATE TABLE IF NOT EXISTS typing_samples (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            cps REAL NOT NULL,
            created_at REAL NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )'''
    )
    cur.execute(
        '''CREATE TABLE IF NOT EXISTS user_preferences (
            user_id INTEGER PRIMARY KEY,
            enable_face INTEGER DEFAULT 1,
            enable_speed INTEGER DEFAULT 1,
            alpha_face REAL DEFAULT 0.5,
            beta_speed REAL DEFAULT 0.5,
            threshold REAL DEFAULT 0.6,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )'''
    )
    conn.commit()
    conn.close()

init_db()

################################################################################
# User model
################################################################################
class User(UserMixin):
    def __init__(self, id, email, password_hash, display_name):
        self.id = id
        self.email = email
        self.password_hash = password_hash
        self.display_name = display_name

    @staticmethod
    def from_row(row):
        return User(row["id"], row["email"], row["password_hash"], row["display_name"])

@login_manager.user_loader
def load_user(user_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    conn.close()
    if row:
        return User.from_row(row)
    return None

################################################################################
# Forms
################################################################################
class RegisterForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    display_name = StringField("Name", validators=[DataRequired(), Length(min=2, max=40)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6)])
    submit = SubmitField("Create account")

class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Sign in")

################################################################################
# Typing Speed Functions
################################################################################
def get_typing_baseline(user_id):
    """Get user's typing speed baseline (mean, std)."""
    conn = get_db()
    rows = conn.execute(
        "SELECT cps FROM typing_samples WHERE user_id=?", (user_id,)
    ).fetchall()
    conn.close()
    
    if not rows or len(rows) < 3:
        return None, None
    
    speeds = [r['cps'] for r in rows]
    mean = np.mean(speeds)
    std = np.std(speeds)
    return mean, std

def score_typing_speed(user_id, current_cps):
    """Score typing speed based on z-score from baseline."""
    mean, std = get_typing_baseline(user_id)
    
    if mean is None:
        return 0.5
    
    if std < 0.01:
        std = 0.5
    
    z = abs(current_cps - mean) / std
    score = max(0.0, 1.0 - (z / 3.0))
    return float(score)

################################################################################
# Face Recognition Module (with Audit Logging)
################################################################################
FACE_REC_AVAILABLE = False
face_recognizer = None
audit_logger = None

try:
    from face_audit_logger import FaceAuditLogger
    from improved_face_recognition import ImprovedFaceRecognition
    
    # Initialize audit logger
    audit_logger = FaceAuditLogger(DATA_DIR)
    
    # Initialize face recognizer with audit logger
    face_recognizer = ImprovedFaceRecognition(MODEL_DIR, audit_logger=audit_logger)
    FACE_REC_AVAILABLE = True
    print("✓ Enhanced face recognition loaded with audit logging")
except ImportError as e:
    print("✗ Face recognition not available")
    print(f"  Error: {e}")
    print("  Install with: pip install face_recognition")

def enroll_face_sample(user_id, image_data_url):
    if not FACE_REC_AVAILABLE:
        return False, "Face recognition not available"
    return face_recognizer.enroll_user(user_id, image_data_url)

def verify_face(user_id, image_data_url, threshold=0.5, return_details=False):
    if not FACE_REC_AVAILABLE:
        return (0.0, False, "Face recognition not available", {}) if return_details else (0.0, False, "Face recognition not available")
    return face_recognizer.verify_user(user_id, image_data_url, threshold, return_details=return_details)

def verify_face_with_motion(user_id, image_data_urls, threshold=0.5):
    """Multi-frame verification with motion analysis."""
    if not FACE_REC_AVAILABLE:
        return 0.0, False, "Face recognition not available"
    return face_recognizer.verify_user_with_motion(user_id, image_data_urls, threshold)

def get_face_enrollment_status(user_id):
    if not FACE_REC_AVAILABLE:
        return 0, "Face recognition not available"
    return face_recognizer.get_enrollment_status(user_id)

################################################################################
# User Preferences
################################################################################
def get_user_preferences(user_id):
    """Get user preferences from database."""
    conn = get_db()
    row = conn.execute("SELECT * FROM user_preferences WHERE user_id=?", (user_id,)).fetchone()
    conn.close()
    
    if row:
        return {
            "enable_face": bool(row["enable_face"]),
            "enable_speed": bool(row["enable_speed"]),
            "alpha_face": float(row["alpha_face"]),
            "beta_speed": float(row["beta_speed"]),
            "threshold": float(row["threshold"])
        }
    else:
        return {
            "enable_face": True,
            "enable_speed": True,
            "alpha_face": 0.5,
            "beta_speed": 0.5,
            "threshold": 0.6
        }

def save_user_preferences(user_id, prefs):
    """Save user preferences to database."""
    if not (0 <= prefs["alpha_face"] <= 1):
        raise ValueError("Alpha must be between 0 and 1")
    if not (0 <= prefs["beta_speed"] <= 1):
        raise ValueError("Beta must be between 0 and 1")
    if not (0 <= prefs["threshold"] <= 1):
        raise ValueError("Threshold must be between 0 and 1")
    
    conn = get_db()
    conn.execute(
        '''INSERT OR REPLACE INTO user_preferences 
           (user_id, enable_face, enable_speed, alpha_face, beta_speed, threshold)
           VALUES (?, ?, ?, ?, ?, ?)''',
        (user_id, 
         int(prefs["enable_face"]), 
         int(prefs["enable_speed"]),
         float(prefs["alpha_face"]),
         float(prefs["beta_speed"]),
         float(prefs["threshold"]))
    )
    conn.commit()
    conn.close()

def load_preferences_to_session(user_id):
    """Load user preferences into session."""
    prefs = get_user_preferences(user_id)
    session["enable_face"] = prefs["enable_face"]
    session["enable_speed"] = prefs["enable_speed"]
    session["ALPHA_FACE"] = prefs["alpha_face"]
    session["BETA_SPEED"] = prefs["beta_speed"]
    session["THRESHOLD"] = prefs["threshold"]
    session.modified = True

################################################################################
# Audit log
################################################################################
def init_logs_table():
    conn = get_db()
    conn.execute(
        '''CREATE TABLE IF NOT EXISTS auth_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            face_score REAL,
            speed_score REAL,
            decision REAL,
            allowed INTEGER,
            step_up INTEGER,
            created_at REAL NOT NULL,
            meta TEXT
        )'''
    )
    conn.commit()
    conn.close()

init_logs_table()

def log_auth(user_id, face_score, speed_score, decision, allowed, step_up, meta=None):
    conn = get_db()
    conn.execute(
        "INSERT INTO auth_logs (user_id, face_score, speed_score, decision, allowed, step_up, created_at, meta) VALUES (?, ?, ?, ?, ?, ?, strftime('%s','now'), ?)",
        (user_id, float(face_score), float(speed_score or 0), float(decision), int(bool(allowed)), int(bool(step_up)), json.dumps(meta or {}))
    )
    conn.commit()
    conn.close()

################################################################################
# Routes
################################################################################
@app.route("/")
def index():
    if current_user.is_authenticated:
        if session.get("pending_verification", False):
            return redirect(url_for("fusion_gate"))
        return redirect(url_for("dashboard"))
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        name  = form.display_name.data.strip()
        pw    = form.password.data
        conn = get_db()
        try:
            conn.execute(
                "INSERT INTO users (email, password_hash, display_name) VALUES (?, ?, ?)",
                (email, generate_password_hash(pw), name)
            )
            conn.commit()
        except sqlite3.IntegrityError:
            flash("Email already in use.", "danger")
            conn.close()
            return render_template("register.html", form=form)
        user_row = conn.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        conn.close()
        user = User.from_row(user_row)
        login_user(user)
        
        load_preferences_to_session(user.id)
        session["pending_verification"] = False
        flash("Account created!", "success")
        return redirect(url_for("dashboard"))
    return render_template("register.html", form=form)

@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        pw    = form.password.data
        conn = get_db()
        row = conn.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        conn.close()
        if not row or not check_password_hash(row["password_hash"], pw):
            flash("Invalid email or password.", "danger")
            return render_template("login.html", form=form)

        user = User.from_row(row)
        login_user(user)
        
        load_preferences_to_session(user.id)
        session["pending_verification"] = True
        session["needs_step_up"] = False
        session.modified = True
        
        print(f"DEBUG LOGIN - Loaded preferences: Face={session.get('enable_face')}, Speed={session.get('enable_speed')}")
        
        return redirect(url_for("fusion_gate"))
    return render_template("login.html", form=form)

@app.route("/dashboard")
@require_verified
def dashboard():
    return render_template("dashboard.html")

@app.route("/typing")
@require_verified
def typing():
    mean, std = get_typing_baseline(current_user.id)
    return render_template("typing.html", 
                         baseline_mean=mean, 
                         baseline_std=std)

@app.route("/settings", methods=["GET", "POST"])
@require_verified
def settings():
    if request.method == "POST":
        try:
            prefs = {
                "enable_face": "enable_face" in request.form,
                "enable_speed": "enable_speed" in request.form,
                "alpha_face": float(request.form.get("ALPHA_FACE", 0.5)),
                "beta_speed": float(request.form.get("BETA_SPEED", 0.5)),
                "threshold": float(request.form.get("THRESHOLD", 0.6))
            }
            
            save_user_preferences(current_user.id, prefs)
            
            session["enable_face"] = prefs["enable_face"]
            session["enable_speed"] = prefs["enable_speed"]
            session["ALPHA_FACE"] = prefs["alpha_face"]
            session["BETA_SPEED"] = prefs["beta_speed"]
            session["THRESHOLD"] = prefs["threshold"]
            session.modified = True
            
            flash("Settings saved permanently.", "success")
        except ValueError as e:
            flash(str(e), "danger")
        
        return redirect(url_for("settings"))
    
    prefs = get_user_preferences(current_user.id)
    
    return render_template("settings.html",
                         enable_face=prefs["enable_face"],
                         enable_speed=prefs["enable_speed"],
                         alpha=prefs["alpha_face"],
                         beta=prefs["beta_speed"],
                         threshold=prefs["threshold"])

@app.route("/fusion-gate")
@login_required
def fusion_gate():
    return render_template("fusion_gate.html",
                         enable_face=session.get("enable_face", True),
                         enable_speed=session.get("enable_speed", True),
                         typing_window=10)

@app.route("/face")
@require_verified
def face():
    status_msg = "Not enrolled"
    if FACE_REC_AVAILABLE:
        num_samples, status_msg = get_face_enrollment_status(current_user.id)
    return render_template("face.html", face_status=status_msg)

@app.route("/logs")
@require_verified
def logs():
    conn = get_db()
    rows = conn.execute(
        "SELECT l.created_at, u.display_name, l.face_score, l.speed_score, l.decision, l.allowed, l.step_up, l.meta FROM auth_logs l JOIN users u ON u.id=l.user_id ORDER BY l.id DESC LIMIT 500"
    ).fetchall()
    conn.close()
    
    out = []
    from datetime import datetime
    for r in rows:
        ts = datetime.utcfromtimestamp(r["created_at"]).strftime("%Y-%m-%d %H:%M:%S UTC")
        out.append({
            "ts": ts,
            "user": r["display_name"],
            "face_score": r["face_score"],
            "speed_score": r["speed_score"],
            "decision": r["decision"],
            "allowed": bool(r["allowed"]),
            "step_up": bool(r["step_up"]),
            "meta": r["meta"]
        })
    return render_template("logs.html", logs=out)

@app.route("/face-audit")
@require_verified
def face_audit():
    """View detailed face verification audit logs."""
    if not audit_logger:
        flash("Audit logging not available", "warning")
        return redirect(url_for("dashboard"))
    
    attempts = audit_logger.get_user_attempts(current_user.id, limit=50)
    return render_template("face_audit.html", attempts=attempts)

@app.route("/face-audit/download")
@require_verified
def face_audit_download():
    """Download face audit CSV for current user."""
    if not audit_logger:
        return jsonify({"error": "Audit logging not available"}), 503
    
    output_path = DATA_DIR / f"user_{current_user.id}_face_audit.csv"
    audit_logger.export_user_report(current_user.id, output_path)
    
    return send_file(
        output_path,
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'face_audit_user_{current_user.id}.csv'
    )

@app.route("/face-audit/download-all")
@require_verified
def face_audit_download_all():
    """Download complete face audit CSV."""
    if not audit_logger:
        return jsonify({"error": "Audit logging not available"}), 503
    
    return send_file(
        audit_logger.csv_path,
        mimetype='text/csv',
        as_attachment=True,
        download_name='face_verification_audit_complete.csv'
    )

################################################################################
# API Routes
################################################################################
@app.route("/api/typing/enroll", methods=["POST"])
@login_required
def api_typing_enroll():
    data = request.get_json(force=True)
    cps = float(data.get("cps", 0))
    
    conn = get_db()
    conn.execute(
        "INSERT INTO typing_samples (user_id, cps, created_at) VALUES (?, ?, ?)",
        (current_user.id, cps, time.time())
    )
    conn.commit()
    conn.close()
    
    mean, std = get_typing_baseline(current_user.id)
    return jsonify({"ok": True, "baseline_mean": mean, "baseline_std": std})

@app.route("/api/typing/submit", methods=["POST"])
@login_required
def api_typing_submit():
    data = request.get_json(force=True)
    cps = float(data.get("cps", 0))
    
    speed_score = score_typing_speed(current_user.id, cps)
    session["speed_score"] = speed_score
    session.modified = True
    
    print(f"DEBUG TYPING - CPS: {cps:.2f}, Speed Score: {speed_score:.3f}")
    
    return jsonify({"speed_score": speed_score, "cps": cps})

@app.route("/api/face/enroll", methods=["POST"])
@login_required
def api_face_enroll():
    if not FACE_REC_AVAILABLE:
        return jsonify({"ok": False, "message": "Face recognition not available"}), 500
    
    data = request.get_json(force=True)
    image_data = data.get("image", "")
    
    if not image_data:
        return jsonify({"ok": False, "message": "No image data"}), 400
    
    success, message = enroll_face_sample(current_user.id, image_data)
    return jsonify({"ok": bool(success), "message": message})

@app.route("/api/face/score", methods=["POST"])
@login_required
def api_face_score():
    """Face scoring with comprehensive audit logging."""
    t0 = time.perf_counter()

    if not FACE_REC_AVAILABLE:
        return jsonify({"ok": False, "message": "Face recognition not available"}), 503

    try:
        payload = request.get_json(silent=True) or {}
        image_data = (
            payload.get("image_data")
            or payload.get("image")
            or payload.get("imageData")
        )
        if not image_data or "base64," not in image_data:
            return jsonify({"ok": False, "message": "Missing or invalid image_data"}), 400

        # Compute face score with full audit trail
        score, is_match, message, details = verify_face(
            current_user.id,
            image_data,
            return_details=True
        )

        # Keep in session for fusion
        session["face_score"] = float(score)
        session["face_verified"] = bool(is_match)
        session.modified = True

        # Convert numpy types to native Python types for JSON serialization
        def ensure_serializable(obj):
            """Recursively ensure all values are JSON serializable."""
            if isinstance(obj, (np.bool_, bool)):
                return bool(obj)
            elif isinstance(obj, (np.integer, np.int64, np.int32, int)):
                return int(obj)
            elif isinstance(obj, (np.floating, np.float64, np.float32, float)):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, dict):
                return {str(k): ensure_serializable(v) for k, v in obj.items()}
            elif isinstance(obj, (list, tuple)):
                return [ensure_serializable(item) for item in obj]
            elif obj is None:
                return None
            else:
                return str(obj)
        
        # Clean details for JSON response
        clean_details = ensure_serializable(details)

        elapsed = time.perf_counter() - t0
        return jsonify({
            "ok": True,
            "face_score": float(score),
            "is_match": bool(is_match),
            "message": str(message),
            "details": clean_details,
            "processing_time": float(elapsed),
            "audit_logged": True
        })

    except TypeError as e:
        # JSON serialization error
        elapsed = time.perf_counter() - t0
        print(f"ERROR: JSON serialization failed: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "ok": False,
            "message": f"Serialization error: {str(e)}",
            "processing_time": float(elapsed),
        }), 500
    except Exception as e:
        elapsed = time.perf_counter() - t0
        print(f"ERROR: Face scoring failed: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "ok": False,
            "message": f"face_score_error: {str(e)}",
            "processing_time": float(elapsed),
        }), 500
        
@app.route("/api/face/baseline", methods=["GET"])
@login_required
def api_face_baseline():
    if not FACE_REC_AVAILABLE:
        return jsonify({"ok": False, "message": "Face recognition not available"}), 500
    try:
        baseline = face_recognizer._load_baseline_metrics(current_user.id)
        return jsonify({"ok": True, "baseline": baseline})
    except Exception as e:
        return jsonify({"ok": False, "message": str(e)}), 500

@app.route("/api/face/score-motion", methods=["POST"])
@login_required
def api_face_score_motion():
    """Multi-frame face verification with motion analysis."""
    if not FACE_REC_AVAILABLE:
        return jsonify({"ok": False, "message": "Face recognition not available"}), 500
    
    start_time = time.time()
    data = request.get_json(force=True)
    image_frames = data.get("frames", [])
    
    if len(image_frames) < 2:
        return jsonify({"ok": False, "message": "Need at least 2 frames"}), 400
    
    score, is_match, message = verify_face_with_motion(current_user.id, image_frames)
    session["face_score"] = float(score)
    session["face_verified"] = bool(is_match)
    session.modified = True
    
    elapsed = time.time() - start_time
    print(f"DEBUG FACE MOTION - Score: {score:.3f}, Match: {is_match}, Frames: {len(image_frames)}, Time: {elapsed:.3f}s")
    
    return jsonify({
        "face_score": float(score),
        "is_match": bool(is_match),
        "message": str(message),
        "processing_time": elapsed,
        "frames_processed": len(image_frames)
    })

@app.route("/api/face/fallback", methods=["POST"])
@login_required
def api_face_fallback():
    session["face_score"] = 0.0
    session["face_verified"] = False
    return jsonify({"ok": True, "fallback": True})

@app.route("/api/fuse", methods=["POST"])
@login_required
def api_fuse():
    F = float(session.get("face_score", 0.0))
    S = float(session.get("speed_score", 0.5))
    
    print(f"DEBUG FUSION - Face: {F:.3f}, Speed: {S:.3f}")
    
    alpha = float(session.get("ALPHA_FACE", 0.5))
    beta = float(session.get("BETA_SPEED", 0.5))
    threshold = float(session.get("THRESHOLD", 0.6))
    
    enable_face = session.get("enable_face", True)
    enable_speed = session.get("enable_speed", True)
    
    print(f"DEBUG FUSION - Enabled: Face={enable_face}, Speed={enable_speed}")
    print(f"DEBUG FUSION - Weights: α={alpha}, β={beta}, threshold={threshold}")
    
    if enable_face and enable_speed:
        total_weight = alpha + beta
        normalized_alpha = alpha / total_weight
        normalized_beta = beta / total_weight
        D = normalized_alpha * F + normalized_beta * S
    elif enable_face:
        D = F
    elif enable_speed:
        D = S
    else:
        # Both disabled - rely on password authentication only
        # User already passed password check to reach this point
        D = 1.0
    
    print(f"DEBUG FUSION - Decision Score: {D:.3f}")
    
    allowed = D >= threshold
    needs_step_up = (D < threshold and D >= (threshold * 0.8))
    
    if allowed or needs_step_up:
        session["pending_verification"] = False
        session.modified = True
        print("DEBUG FUSION - Verification passed, cleared pending flag")
    
    session["needs_step_up"] = needs_step_up
    
    log_auth(current_user.id, F, S, D, allowed, needs_step_up, 
             {"enabled": {"face": enable_face, "speed": enable_speed}})
    
    return jsonify({"decision_score": D, "allowed": allowed, "needs_step_up": needs_step_up})

@app.route("/otp", methods=["GET", "POST"])
@login_required
def otp():
    if request.method == "GET":
        if not session.get("needs_step_up"):
            return redirect(url_for("dashboard"))
        code = f"{secrets.randbelow(1000000):06d}"
        expires = time.time() + 180
        conn = get_db()
        conn.execute(
            "INSERT INTO otps (user_id, code, expires_at, created_at) VALUES (?, ?, ?, ?)",
            (current_user.id, code, expires, time.time())
        )
        conn.commit()
        conn.close()
        return render_template("otp.html", otp_code=code)

    code_entered = request.form.get("code", "").strip()
    conn = get_db()
    try:
        conn.execute("BEGIN EXCLUSIVE")
        row = conn.execute(
            "SELECT * FROM otps WHERE user_id=? AND consumed=0 ORDER BY id DESC LIMIT 1",
            (current_user.id,)
        ).fetchone()
        
        if not row:
            conn.rollback()
            flash("No OTP to verify.", "danger")
            return redirect(url_for("dashboard"))
        
        if time.time() > row["expires_at"]:
            conn.execute("UPDATE otps SET consumed=1 WHERE id=?", (row["id"],))
            conn.commit()
            flash("OTP expired.", "danger")
            return redirect(url_for("login"))
        
        if code_entered != row["code"]:
            conn.rollback()
            flash("Incorrect OTP.", "danger")
            return redirect(url_for("otp"))
        
        conn.execute("UPDATE otps SET consumed=1 WHERE id=?", (row["id"],))
        conn.commit()
        flash("Step-up verification passed.", "success")
        session["needs_step_up"] = False
        session["pending_verification"] = False
        session.modified = True
    finally:
        conn.close()
    
    return redirect(url_for("dashboard"))

@app.route("/logout")
@login_required
def logout():
    logout_user()
    session.clear()
    flash("Signed out.", "info")
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)