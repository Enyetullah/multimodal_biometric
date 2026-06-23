# Postman API Test Plan - Phase 2

## Objective

The objective of this phase is to verify backend API behavior for the multimodal authentication system using Postman.

The tests cover successful requests, invalid requests, authentication/session behavior, score calculations, and fusion decision responses.

## Application Under Test

The application is a Flask-based multimodal authentication prototype with API endpoints for typing-speed verification, face verification, motion-based face verification, fallback behavior, and fusion decision logic.

## Features in Scope

| Feature | Endpoint | Purpose |
|---|---|---|
| Typing enrollment | `POST /api/typing/enroll` | Store CPS samples and update typing baseline |
| Typing scoring | `POST /api/typing/submit` | Return typing-speed score for current CPS |
| Face enrollment | `POST /api/face/enroll` | Store face sample for the logged-in user |
| Face scoring | `POST /api/face/score` | Return face score, match result, processing time, and audit status |
| Face baseline | `GET /api/face/baseline` | Return stored face baseline metrics |
| Motion verification | `POST /api/face/score-motion` | Verify multiple frames and return motion-based face result |
| Face fallback | `POST /api/face/fallback` | Set face score to zero and continue with fallback behavior |
| Fusion decision | `POST /api/fuse` | Combine stored face and typing scores into a final decision |

## Out of Scope

- Full UI/browser testing
- pytest automation
- Load testing
- Production penetration testing
- Advanced biometric spoofing research beyond request/response validation

## Test Environment

| Item | Value |
|---|---|
| Tool | Postman |
| Application URL | `http://localhost:5000` |
| Framework | Flask |
| Database | SQLite |
| Authentication | Flask session cookie |
| Request format | JSON |

## Entry Criteria

- Application is running locally.
- A test user account exists.
- The user is logged in from the browser.
- The browser session cookie is copied into the Postman environment.
- Typing baseline exists for typing-score tests.
- Face enrollment exists for face-score tests.
- Base64 image data is available for face API tests.

## Exit Criteria

- Main API endpoints have been executed.
- Positive and negative API results are recorded.
- Response status codes are documented.
- Important response fields are validated.
- Failed cases are added to the bug report file.
- Postman execution screenshots are added to the screenshots folder.
