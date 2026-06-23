# API Test Summary Report - Phase 2

## Project Name

Multimodal Biometric Authentication System

## Testing Phase

Phase 2: API Testing with Postman

## Objective

API testing was performed for the backend authentication endpoints. The test set covered typing-speed requests, face verification requests, motion-based face verification, fallback behavior, protected API access, and final fusion decisions.

The main purpose of this phase was to validate backend API behavior, confirm JSON responses, check session-protected routes, test normal and invalid request bodies, and document blocked areas that require valid base64 image or motion-frame data.

## API Areas Covered

| Area | Endpoints |
|---|---|
| Typing-speed enrollment | `POST /api/typing/enroll` |
| Typing-speed scoring | `POST /api/typing/submit` |
| Face enrollment | `POST /api/face/enroll` |
| Face scoring | `POST /api/face/score` |
| Face baseline retrieval | `GET /api/face/baseline` |
| Motion-based face verification | `POST /api/face/score-motion` |
| Face fallback | `POST /api/face/fallback` |
| Fusion decision | `POST /api/fuse` |
| Protected API access | Authenticated API routes requiring a valid Flask session cookie |

## Test Environment

| Field | Value |
|---|---|
| Application URL | `http://127.0.0.1:5000` |
| Testing Tool | Postman |
| Browser Login Required | Yes |
| Session Cookie Required | Yes |
| Postman Environment Used | Yes |
| Face Image Data Available | No |
| Base64 Motion Frame Data Available | No |

## API Test Execution Status

| Status | Count |
|---|---:|
| Passed | 15 |
| Failed | 0 |
| Blocked | 3 |
| Needs Improvement | 0 |
| Not Run | 0 |
| Total | 18 |

## Negative API Test Status

| Status | Count |
|---|---:|
| Passed | 11 |
| Failed | 1 |
| Blocked | 2 |
| Needs Improvement | 1 |
| Not Run | 0 |
| Total | 15 |

## Overall Phase 2 Status

| Status | Count |
|---|---:|
| Passed | 26 |
| Failed | 1 |
| Blocked | 5 |
| Needs Improvement | 1 |
| Not Run | 0 |
| Total | 33 |

## Tests Blocked by Missing Image Data

The following tests could not be fully completed because valid base64 image or motion-frame data was not available in Postman:

| Test Case ID | Reason |
|---|---|
| API-006 | Valid face enrollment requires a real base64 face image. |
| API-008 | Valid face scoring requires a real base64 face image. |
| API-012 | Valid motion scoring requires multiple valid base64 image frames. |
| NAPI-011 | Two-frame motion testing requires valid base64 frame data. |
| NAPI-015 | Static image replay testing requires valid face image data. |

## Screenshots Captured

| Screenshot File | Related Test |
|---|---|
| `screenshots/AP-001.png` | API-001 |
| `screenshots/API-003.png` | API-003 |
| `screenshots/API-004.png` | API-004 |
| `screenshots/API-005.png` | API-005 |
| `screenshots/API-011.png` | API-011 |
| `screenshots/API-013.png` | API-013 |
| `screenshots/API-014.png` | API-014 |
| `screenshots/API-015.png` | API-015 |

## Current Findings

| Finding | Status |
|---|---|
| Typing enrollment API returned baseline fields successfully. | Passed |
| Typing submit API returned speed scores between 0 and 1. | Passed |
| Slow typing and very fast typing produced lower scores than normal typing. | Passed |
| Face baseline endpoint returned saved baseline metrics. | Passed |
| One-frame motion request was rejected with `"Need at least 2 frames"`. | Passed |
| Face fallback endpoint returned `ok: true` and `fallback: true`. | Passed |
| Fusion endpoint returned a JSON decision response with `decision_score`, `allowed`, and `needs_step_up`. | Passed |
| Protected API request without a valid session was not treated as authenticated. | Passed |
| Non-numeric CPS input did not return a clean validation response. | Confirmed Issue |
| Negative CPS values were handled without crashing but were not clearly rejected. | Needs Improvement |
| Valid face-image API testing could not be completed without base64 image data. | Blocked |
| Valid motion-frame API testing could not be completed without base64 frame data. | Blocked |
| Static image of enrolled user may pass face verification. | Confirmed from Phase 1 testing |

## Bugs and Findings Logged

| Bug ID | Summary | Severity | Status |
|---|---|---|---|
| BUG-API-001 | Non-numeric CPS input does not return a clean validation response | Medium | Confirmed |
| BUG-API-002 | Negative CPS values are not clearly rejected | Low to Medium | Needs Improvement |
| BUG-API-003 | Motion frame validation could not be fully tested | Medium | Blocked |
| BUG-API-004 | Static image of enrolled user may pass face verification | High | Confirmed from Phase 1 testing |

## Notes

- Most API endpoints require a valid Flask session cookie.
- Postman must use the same host as the browser session, which was `http://127.0.0.1:5000`.
- The Postman environment must contain the active `session_cookie` value.
- If the session cookie is missing or invalid, protected endpoints may return the sign-in page instead of JSON.
- Typing-speed endpoints were successfully tested with valid, slow, fast, missing, negative, and unrealistic CPS values.
- Valid face enrollment and valid face scoring were blocked because no real base64 face image data was available in Postman.
- Motion-based face verification was partially tested. The one-frame validation case passed, but valid multi-frame motion testing was blocked because no valid base64 frame data was available.
- Static image replay behavior remains an important security finding from Phase 1 manual testing and should be retested through API testing later when valid image data is available.

## Conclusion

Phase 2 API testing confirmed that the main typing, fallback, baseline, fusion, and protected-route behaviors work through Postman when a valid session cookie is provided.

The typing-speed APIs returned expected scores for normal, slow, and very fast CPS values. The face fallback and fusion endpoints also returned valid JSON responses. Protected API access correctly required authentication.

The main limitations in this phase were related to valid face-image and motion-frame data. Tests that required real base64 image input were marked as blocked instead of passed or failed.

The main issues found were non-numeric CPS validation, negative CPS handling, incomplete motion-frame verification coverage, and the previously confirmed static-image face verification weakness.