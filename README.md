# Multimodal Biometrics Prototype (Flask)

A research prototype implementing **decision-level fusion** of a simulated physiological factor (password proxy) and **behavioral biometrics** (keystroke dynamics + mouse movement). It supports:

- Registration/Login (password used as stand-in for the physiological factor)
- Behavioral enrollment (collect features; train per-user One-Class SVM)
- Fusion at login: `D = α·P + β·B` with thresholding and step-up OTP if behavior looks suspicious
- Simple evaluation page reporting rough FAR/FRR estimates from collected samples

> **NOTE**: This is a research demo only. Do **not** use in production.

## Quickstart

```bash
python -m venv .venv
# Windows (PowerShell):
. .venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt

# Run
python app.py
# Open http://localhost:5000
```

## How to use

1. **Register** an account.
2. Go to **Enroll** and collect at least 8 samples (type and move mouse for 6–8 seconds per sample).
3. **Logout** and then **Login**.
4. On the login page, the checkbox **simulates** your physiological factor (PASS/FAIL).
5. After login, a short behavioral check runs and fuses with the physiological score.
   - If behavior is suspicious while physiological passed, you’ll be asked for a **step-up OTP** (displayed on the page for demo).
6. See **Evaluate** for rough FAR/FRR estimates.

## Config

Environment variables (optional):

- `SECRET_KEY`: Flask session key
- `FUSION_ALPHA` (default `0.5`)
- `FUSION_BETA` (default `0.5`)
- `FUSION_THRESHOLD` (default `0.6`)

## Methodology mapping

- Physiological biometric (prototype): simulated with a server-held score `P ∈ {0,1}` to mimic pass/fail of fingerprint/face check. Replace with native device APIs (e.g., WebAuthn/Passkeys) in future work.
- Behavioral biometrics: browser JS collects keystroke + mouse features; server trains per-user **One-Class SVM** and returns a behavior score `B ∈ [0,1]`.
- Fusion: decision-level `D = α·P + β·B` with step-up when `P=1` but `B<0.5`.
- Metrics: FAR/FRR estimates viewable on `/evaluate` after multiple users collect samples.

## Disclaimer

This system stores derived feature vectors only. No raw video/audio/biometric images are captured. Still, treat all data as sensitive and test locally.


## New: Facial biometric + Logs

- Use **Face** page to enroll 5–10 webcam images. A simple OpenCV pipeline builds a normalized face template per user and scores new captures by cosine similarity (mapped to [0,1]).
- The **fusion gate** now prefers the real **face score** when available (falls back to checkbox if not).
- All decisions are written to **data/app.sqlite → auth_logs** and viewable on the **Logs** page.

## Result and Practical Demonstration:
https://youtu.be/6AVApKvunD0
