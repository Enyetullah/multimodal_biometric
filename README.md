# Multimodal Biometrics Prototype

## Project Overview

This project is a Flask-based research prototype for multimodal authentication. It combines facial biometric verification, behavioral biometrics, and decision-level fusion to explore how multiple authentication signals can be used together during login.

The prototype includes user registration, login, behavioral enrollment, face enrollment, fusion-based access control, step-up OTP verification, authentication logs, evaluation reporting, and a structured QA testing portfolio.

> This project is a research prototype only. It is not intended for production authentication or real-world biometric security use.

## Application Under Test

The application under test is a local Flask authentication prototype.

```text
Local URL: http://localhost:5000
```

The system supports:

- User registration and login
- Behavioral biometric enrollment
- Facial biometric enrollment
- Fusion-based authentication decisions
- OTP step-up verification
- Authentication logs
- Evaluation reporting

## Main Features

- User registration and login
- Behavioral biometric enrollment
- Keystroke dynamics feature collection
- Mouse movement feature collection
- One-Class SVM behavioral model per user
- Webcam-based facial biometric enrollment
- Face verification using OpenCV-based processing
- Decision-level fusion using `D = α·P + β·B`
- Step-up OTP verification when behavior looks suspicious
- Authentication decision logging
- Logs page for reviewing login and fusion outcomes
- Evaluation page with rough FAR and FRR estimates
- Manual QA documentation
- Postman API testing documentation and collection
- Pytest API automation tests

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
| API Testing | Postman |
| Automation Testing | Pytest |
| Version Control | Git / GitHub |

## Authentication Flow

The prototype uses multiple authentication signals.

| Signal | Description |
|---|---|
| Physiological factor | Simulated pass/fail score using a checkbox when face score is not available |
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

Go to the enrollment page and collect behavioral samples. During each sample, type normally and move the mouse so the system can collect keystroke and mouse movement features.

### 3. Enroll Face Samples

Use the Face page to capture webcam images. The system uses these samples to build a simple face template for the current user.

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

The prototype uses a simple OpenCV-based face processing pipeline. It builds a normalized face template from enrollment samples and compares future captures using similarity scoring.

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

Logs are stored locally in:

```text
data/app.sqlite
```

Main log table:

```text
auth_logs
```

## QA Testing Portfolio

This repository also includes a structured QA testing portfolio for the Multimodal Biometrics Prototype. The testing work covers manual testing, API testing with Postman, and automated API testing with Pytest.

### Phase 1: Manual Testing

Manual QA documentation is stored in:

```text
qa-testing/phase-1-manual-testing/
```

This phase includes:

- Manual test plan
- Requirements traceability matrix
- Functional manual test cases
- Negative and edge case tests
- Bug reports and QA findings
- Regression checklist
- Test execution template
- Manual test summary report
- Screenshots of important test results

Main areas tested:

- User registration
- Login validation
- Duplicate email handling
- Typing baseline enrollment
- Face enrollment
- Face verification
- Fusion decision behavior
- Settings update flow
- Error handling

### Phase 2: Postman API Testing

Postman API testing documentation is stored in:

```text
qa-testing/phase-2-postman-api-testing/
```

Postman collection and environment files are stored in:

```text
postman/
```

This phase includes:

- Postman API test plan
- Postman setup and authentication notes
- API endpoints under test
- Positive API test cases
- Negative and edge API test cases
- API bug reports and findings
- Test execution template
- API test summary report
- Screenshots of API test execution

Main API areas tested:

- Authentication protection
- Typing behavior endpoints
- Face enrollment and verification endpoints
- Fusion decision endpoints
- Negative API behavior
- Invalid or missing request data

### Phase 3: Pytest API Automation

Pytest API automation files are stored in:

```text
tests/
```

Phase 3 documentation is stored in:

```text
qa-testing/phase-3-pytest-api-automation/
```

This phase includes:

- Pytest automation test plan
- Setup and run instructions
- Automated API test cases
- Known limitations and blocked tests
- Execution report template
- Pytest summary report

Automated test areas include:

- Authentication protection tests
- Typing API tests
- Face API negative tests
- Fusion API tests

## How to Run the Application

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

## How to Run the Automated Tests

Install the test requirements:

```bash
pip install -r requirements-test.txt
```

Run the Pytest API automation suite:

```bash
python -m pytest -v
```

The application should be running locally before executing tests that depend on live endpoints.

## Postman Testing

Import the following files into Postman:

```text
postman/multimodal-auth-api-tests.postman_collection.json
postman/multimodal-auth-local.postman_environment.json
```

Then select the local environment and run the collection against the local Flask application.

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

## Repository Structure

```text
.
├── app.py
├── config.py
├── requirements.txt
├── requirements-test.txt
├── improved_face_recognition.py
├── face_audit_logger.py
├── analyze_audit.py
├── postman/
│   ├── multimodal-auth-api-tests.postman_collection.json
│   └── multimodal-auth-local.postman_environment.json
├── qa-testing/
│   ├── phase-1-manual-testing/
│   │   ├── 01-manual-test-plan.md
│   │   ├── 02-requirements-traceability-matrix.md
│   │   ├── 03-manual-test-cases.md
│   │   ├── 04-negative-and-edge-case-tests.md
│   │   ├── 05-bug-reports-and-qa-findings.md
│   │   ├── 06-regression-checklist.md
│   │   ├── 07-test-execution-template.md
│   │   ├── 08-manual-test-summary-report.md
│   │   └── screenshots/
│   ├── phase-2-postman-api-testing/
│   │   ├── 00-phase-2-overview.md
│   │   ├── 01-postman-api-test-plan.md
│   │   ├── 02-postman-setup-and-authentication.md
│   │   ├── 03-api-endpoints-under-test.md
│   │   ├── 04-postman-api-test-cases.md
│   │   ├── 05-negative-and-edge-api-tests.md
│   │   ├── 06-postman-bug-reports-and-findings.md
│   │   ├── 07-postman-test-execution-template.md
│   │   ├── 08-api-test-summary-report.md
│   │   └── screenshots/
│   └── phase-3-pytest-api-automation/
│       ├── 00-phase-3-overview.md
│       ├── 01-pytest-test-plan.md
│       ├── 02-pytest-setup-and-run-instructions.md
│       ├── 03-automated-test-cases.md
│       ├── 04-known-limitations-and-blocked-tests.md
│       ├── 05-pytest-execution-report-template.md
│       └── 06-pytest-summary-report.md
├── tests/
│   ├── conftest.py
│   ├── test_auth_protection.py
│   ├── test_face_api_negative.py
│   ├── test_fusion_api.py
│   └── test_typing_api.py
├── data/
│   └── app.sqlite
├── models/
│   └── user-specific model files
├── templates/
├── static/
└── README.md
```

## Files Not Included in Git

The following files should not be committed because they are local runtime, cache, database, or model artifacts:

```text
.venv/
__pycache__/
.pytest_cache/
data/app.sqlite
data/*.csv
models/*.pkl
*.pyc
```

These files can be recreated locally when the project is installed and run.

## Security and Privacy Notes

This project is designed for local experimentation.

Important limitations:

- It is not production-ready
- It does not provide enterprise-grade biometric security
- The OTP is displayed on the page for demo purposes
- The face verification method is simplified
- FAR and FRR values are rough estimates
- Local database and model files may contain sensitive test data
- Biometric-related data should be handled carefully even in a prototype

The system stores derived feature vectors and model data. It does not store raw video or audio, but webcam captures, templates, or derived face data may still be sensitive depending on how the project is configured.

## Future Improvements

Possible future improvements include:

- Replacing simulated physiological input with WebAuthn or passkeys
- Improving face anti-spoofing and liveness detection
- Adding stronger face verification models
- Encrypting biometric templates and model files
- Improving behavioral feature engineering
- Adding more detailed evaluation metrics
- Expanding automated test coverage
- Adding GitHub Actions CI for Pytest tests
- Separating development and production configuration
- Adding Docker support

## Final Result

This project combines multimodal authentication research with structured QA testing. It includes a working Flask authentication prototype, facial biometric verification, behavioral biometric modeling, decision-level fusion, OTP step-up authentication, logging, evaluation reporting, manual QA documentation, Postman API testing, and Pytest API automation.

## Author

Enyetullah Rahimullah
