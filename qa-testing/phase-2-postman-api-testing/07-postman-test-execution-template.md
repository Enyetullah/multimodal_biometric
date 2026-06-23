# Postman Test Execution Template - Phase 2

## Test Session Information

| Field | Value |
|---|---|
| Tester | Enyetullah Rahimullah |
| Date | 2026-06-14 |
| Application URL | `http://127.0.0.1:5000` |
| Browser login completed? | Yes |
| Session cookie added to Postman? | Yes |
| Postman environment used? | Yes |
| Face image data available? | No |
| Notes | API testing was completed with an authenticated Postman session. Typing, baseline, fallback, fusion, and protected-route behavior were tested. Valid face-image and valid motion-frame tests were blocked because base64 image/frame test data was not available in Postman. |

## Execution Table

| Test Case ID | Endpoint | Expected Result | Actual Result | Status | Evidence | Bug ID |
|---|---|---|---|---|---|---|
| API-001 | POST `/api/typing/enroll` | Status 200; baseline fields returned | Status 200 returned. Response contained `ok: true`, `baseline_mean`, and `baseline_std`. | Pass | `screenshots/AP-001.png` |  |
| API-002 | POST `/api/typing/enroll` | Baseline updates after multiple samples | Status 200 returned after multiple enrollment requests. Baseline values updated and response contained baseline fields. | Pass |  |  |
| API-003 | POST `/api/typing/submit` | Speed score returned | Status 200 returned. Response contained `cps: 5.2` and `speed_score: 0.9795582481730356`. | Pass | `screenshots/API-003.png` |  |
| API-004 | POST `/api/typing/submit` | Slow CPS returns lower score | Status 200 returned. Response contained `cps: 1.0` and `speed_score: 0.3681074801092302`, which was lower than the normal typing score. | Pass | `screenshots/API-004.png` |  |
| API-005 | POST `/api/typing/submit` | Fast CPS returns lower score | Status 200 returned. Response contained `cps: 20.0` and `speed_score: 0.0`, which was lower than the normal typing score. | Pass | `screenshots/API-005.png` |  |
| API-006 | POST `/api/face/enroll` | Valid image enrolled | Test could not be completed because valid base64 face image data was not available in Postman. | Blocked |  |  |
| API-007 | POST `/api/face/enroll` | Missing image rejected | Status 400 returned. API rejected the request because no image data was provided. | Pass |  |  |
| API-008 | POST `/api/face/score` | Face score response returned | Test could not be completed because valid base64 face image data was not available in Postman. | Blocked |  |  |
| API-009 | POST `/api/face/score` | Missing image rejected | Status 400 returned. API rejected the request because image data was missing. | Pass |  |  |
| API-010 | POST `/api/face/score` | Invalid image rejected | Status 400 returned. API rejected invalid image data safely without crashing. | Pass |  |  |
| API-011 | GET `/api/face/baseline` | Baseline response returned | Status 200 returned. Response contained a `baseline` object with face-quality metrics. | Pass | `screenshots/API-011.png` |  |
| API-012 | POST `/api/face/score-motion` | Motion score response returned | Test could not be completed because valid base64 motion frame data was not available in Postman. | Blocked |  | BUG-API-003 |
| API-013 | POST `/api/face/score-motion` | One frame rejected | Status 400 returned. Response contained `ok: false` and message `"Need at least 2 frames"`. | Pass | `screenshots/API-013.png` |  |
| API-014 | POST `/api/face/fallback` | Fallback response returned | Status 200 returned. Response contained `ok: true` and `fallback: true`. | Pass | `screenshots/API-014.png` |  |
| API-015 | POST `/api/fuse` | Fusion decision response returned | Status 200 returned. Response contained `decision_score: 0.8487025980203533`, `allowed: true`, and `needs_step_up: false`. | Pass | `screenshots/API-015.png` |  |
| API-016 | POST `/api/fuse` | Fusion handles face fallback | Status 200 returned after face fallback and typing submit were completed. Response returned a fusion decision safely using the fallback face score and current typing score. | Pass |  |  |
| API-017 | POST `/api/fuse` | Fusion handles default values | Status 200 returned. API returned a JSON fusion decision safely using default session values. | Pass |  |  |
| API-018 | Protected API | Missing session rejected | Request was not treated as authenticated. The application redirected/rendered the sign-in page instead of allowing protected API access. | Pass |  |  |

## Status Summary

| Status | Count |
|---|---:|
| Passed | 15 |
| Failed | 0 |
| Blocked | 3 |
| Needs Improvement | 0 |
| Not Run | 0 |
| Total | 18 |

## Bugs Found

| Bug ID | Summary | Severity | Status |
|---|---|---|---|
| BUG-API-001 | Non-numeric CPS input does not return a clean validation response | Medium | Confirmed |
| BUG-API-002 | Negative CPS values are not clearly rejected | Low to Medium | Needs Improvement |
| BUG-API-003 | Motion frame validation could not be fully tested | Medium | Blocked |
| BUG-API-004 | Static image of enrolled user may pass face verification | High | Confirmed from Phase 1 testing |