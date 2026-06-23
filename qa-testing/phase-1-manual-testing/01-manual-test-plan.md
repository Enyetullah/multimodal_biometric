# Manual Test Plan - Multimodal Biometric Authentication System

## 1. Objective

The objective of this manual test plan is to verify the functionality, security behavior, usability, and reliability of the multimodal biometric authentication system.

The testing focuses on whether the system can:

- Register users correctly.
- Log users in with valid credentials.
- Reject invalid credentials.
- Enforce biometric verification before protected access.
- Enroll typing-speed and face biometric data.
- Score typing-speed and face verification attempts.
- Make correct fusion decisions using face score, typing-speed score, weights, and threshold.
- Store and display authentication logs.
- Handle negative and edge-case behavior safely.

## 2. Application Under Test

The project is a Flask-based authentication prototype that combines password login, face recognition, typing-speed verification, and decision-level fusion.

## 3. Features in Scope

| Feature Area | In Scope |
|---|---|
| Registration | Valid registration, duplicate email, invalid input |
| Login | Valid login, invalid login, redirect to fusion gate |
| Protected Routes | Dashboard, typing page, face page, logs page, settings page |
| Typing Biometrics | Enrollment, baseline creation, speed scoring |
| Face Biometrics | Enrollment, face score, liveness result, verification result |
| Fusion Gate | Face/speed score combination, threshold decision |
| Settings | Enable/disable modalities, alpha, beta, threshold |
| Step-up Flow | Triggered when behavior is suspicious |
| Logs | Auth logs and face audit logs |
| Usability | Error messages, clear instructions, recovery after failure |
| Security Testing | Impostor, low-score, invalid input, spoofing-related risks |

## 4. Test Environment

| Item | Environment |
|---|---|
| Application | Flask local development server |
| Database | SQLite |
| Browser | Chrome or Edge |
| Camera | Local webcam for face enrollment/verification |
| OS | Windows/macOS/Linux local environment |
| Test Data | Test user accounts and manually entered typing samples |

## 6. Test Data

Recommended test accounts:

| User Type | Email Example | Purpose |
|---|---|---|
| Genuine User | `qa.user1@test.com` | Normal registration, login, enrollment, verification |
| Second User / Impostor | `qa.user2@test.com` | Impostor and negative testing |
| Duplicate User | `qa.user1@test.com` | Duplicate registration test |

Recommended typing-speed scenarios:

| Scenario | Description |
|---|---|
| Normal typing | User types naturally near their baseline |
| Slow typing | User types much slower than baseline |
| Fast typing | User types much faster than baseline |
| Empty/invalid behavior | User submits no meaningful behavior data |

## 7. Entry Criteria

Manual testing can begin when:

- The Flask application runs locally.
- Required packages are installed.
- The database initializes successfully.
- The browser can access `http://localhost:5000`.
- A webcam is available for face-related tests, if face tests are being executed.

## 8. Exit Criteria

Phase 1 manual testing is considered complete when:

- Core registration and login tests are executed.
- Typing enrollment and verification tests are executed.
- Face enrollment and verification tests are executed, if webcam setup is available.
- Fusion gate tests are executed.
- Settings and logs tests are executed.
- Negative/edge cases are documented.
- Bugs or QA findings are recorded.
- Regression checklist is created.
- Manual test summary report is completed.

## 9. Risks and Assumptions

| Risk / Assumption | Impact |
|---|---|
| Webcam may not work consistently | Face verification testing may be limited |
| Face recognition dependency may fail to install | Face tests may need to be marked as blocked |
| Typing behavior naturally varies | May cause false rejections |
| Small test sample size | Results show QA process, not production-level statistics |
| Local environment differs from production | Results are local validation only |

