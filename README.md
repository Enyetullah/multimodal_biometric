# Multimodal Biometrics Prototype

## Project Overview

This project is a Flask-based research prototype for multimodal authentication. It combines a simulated physiological factor, facial biometric verification, and behavioral biometrics to explore how multiple authentication signals can be fused into a single login decision.

The system uses decision-level fusion to combine biometric and behavioral scores. If the main authentication signal passes but the behavioral score looks suspicious, the system triggers a step-up OTP verification flow.

> This project is a research prototype only. It is not intended for production authentication or real-world biometric security use.

## Main Features

- User registration and login
- Behavioral biometric enrollment
- Keystroke dynamics feature collection
- Mouse movement feature collection
- One-Class SVM behavioral model per user
- Facial biometric enrollment using webcam captures
- Face verification using OpenCV-based processing
- Decision-level fusion using `D = α·P + β·B`
- Step-up OTP verification for suspicious login behavior
- Authentication decision logging
- Logs page for reviewing login and fusion outcomes
- Evaluation page with rough FAR and FRR estimates

## Application Stack

| Area | Technology |
|---|---|
| Backend | Flask |
| Database | SQLite |
| Forms | Flask-WTF / WTForms |
| Authentication | Flask-Login |
| Behavioral Modeling | scikit-learn One-Class SVM |
| Face Processing | OpenCV |
| Data Storage | SQLite database and local model files |
| Frontend | HTML, CSS, JavaScript |

## Authentication Flow

The prototype uses three main authentication signals:

| Signal | Description |
|---|---|
| Physiological factor | Simulated pass/fail score using a checkbox or replaced by face score when available |
| Facial biometric | Webcam-based face enrollment and verification using OpenCV |
| Behavioral biometric | Keystroke and mouse behavior scored using a per-user One-Class SVM model |

During login, the system calculates a fused decision score:

```text
D = α·P + β·B
```

Where:

| Symbol | Meaning |
|---|---|
| `P` | Physiological or face verification score |
| `B` | Behavioral biometric score |
| `α` | Weight for the physiological/face factor |
| `β` | Weight for the behavioral factor |
| `D` | Final fused decision score |

If the final score is above the configured threshold, access is granted. If the primary factor passes but behavior appears suspicious, the system triggers an OTP step-up verification.

## Project Workflow

### 1. Register a User

Create a new account using the registration page.

### 2. Enroll Behavioral Samples

Go to the enrollment page and collect at least 8 behavioral samples. During each sample, type normally and move the mouse for several seconds so the system can collect keystroke and mouse movement features.

### 3. Enroll Face Samples

Use the Face page to capture several webcam images. The system uses these samples to build a simple face template for the current user.

### 4. Login

Log out and log back in. During login, the system evaluates the available authentication signals and applies the decision-level fusion rule.

### 5. Step-Up Verification

If the face or simulated physiological factor passes but behavioral activity looks suspicious, the system requests an OTP. For demo purposes, the OTP is displayed on the page.

### 6. Review Logs and Evaluation

Use the Logs page to review authentication decisions and the Evaluate page to view rough FAR and FRR estimates based on collected samples.

## Behavioral Biometrics

The behavioral biometric module collects browser-based interaction features.

Examples of collected behavior include:

- Key hold time
- Key latency
- Typing speed
- Mouse movement speed
- Mouse movement path behavior
- Mouse idle behavior

These features are used to train a user-specific One-Class SVM model. The model estimates whether a new login attempt behaves similarly to the enrolled user behavior.

## Facial Biometric Module

The face module allows the user to enroll webcam images and verify a new capture during authentication.

The prototype uses a simple OpenCV-based face processing pipeline. It builds a normalized face template from enrollment samples and compares future captures using cosine similarity.

The face score is mapped to a range between 0 and 1 and can be used as the primary physiological score in the fusion gate.

## Decision Logging

Authentication decisions are written to the local SQLite database.

The logs include information such as:

- User ID
- Authentication attempt time
- Face or physiological score
- Behavioral score
- Fused decision score
- Final decision
- Step-up OTP requirement

Logs are stored in:

```text
data/app.sqlite
```

Main log table:

```text
auth_logs
```

## Evaluation

The evaluation page provides rough FAR and FRR estimates using stored authentication samples.

| Metric | Meaning |
|---|---|
| FAR | False Acceptance Rate |
| FRR | False Rejection Rate |

These metrics are included for experimentation and learning. They should not be treated as production-grade biometric evaluation results.

## Project Structure

```text
.
├── app.py
├── config.py
├── requirements.txt
├── improved_face_recognition.py
├── face_audit_logger.py
├── analyze_audit.py
├── data/
│   └── app.sqlite
├── models/
│   └── user-specific model files
├── templates/
├── static/
└── README.md
```

## Installation

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd <your-repository-folder>
```

### 2. Create a Virtual Environment

#### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

#### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
python app.py
```

Open the application in your browser:

```text
http://localhost:5000
```

## Configuration

The application supports optional environment variables.

| Variable | Default | Purpose |
|---|---|---|
| `SECRET_KEY` | Development value | Flask session secret key |
| `FUSION_ALPHA` | `0.5` | Weight for physiological/face score |
| `FUSION_BETA` | `0.5` | Weight for behavioral score |
| `FUSION_THRESHOLD` | `0.6` | Final decision threshold |

Example:

```powershell
$env:FUSION_ALPHA="0.6"
$env:FUSION_BETA="0.4"
$env:FUSION_THRESHOLD="0.65"
python app.py
```

## Security and Privacy Notes

This project is designed for local experimentation.

Important limitations:

- It is not production-ready
- It does not provide enterprise-grade biometric security
- The OTP is displayed on the page for demo purposes
- The face verification method is simplified
- The FAR and FRR values are rough estimates
- Data should be treated as sensitive even in a local prototype

The system stores derived feature vectors and model data. It does not store raw video or audio, but webcam images or derived face data may still be sensitive depending on how the project is configured.

## Future Improvements

Possible future improvements include:

- Replacing simulated physiological input with WebAuthn or passkeys
- Improving face anti-spoofing and liveness detection
- Adding stronger face verification models
- Encrypting biometric templates and model files
- Improving behavioral feature engineering
- Adding more detailed evaluation metrics
- Adding automated tests for authentication flows
- Separating development and production configuration
- Adding Docker support

## Final Result

This project demonstrates a working multimodal authentication prototype with decision-level fusion, behavioral modeling, face verification, OTP step-up authentication, logging, and basic evaluation.

## Author

Enyetullah Rahimullah
