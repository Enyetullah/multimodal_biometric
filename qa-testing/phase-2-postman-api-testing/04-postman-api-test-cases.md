# Postman API Test Cases - Phase 2

## Status Key

| Status | Meaning |
|---|---|
| Pass | API response matched expected result |
| Fail | API response did not match expected result |
| Blocked | Could not execute because of setup, session, image, or dependency issue |
| Needs Improvement | Endpoint works but has a validation, security, or reliability concern |
| Not Run | Test case created but not executed yet |

## API Test Cases

| Test Case ID | Endpoint | Scenario | Request Body | Expected Result | Actual Result | Status | Evidence |
|---|---|---|---|---|---|---|---|
| API-001 | POST `/api/typing/enroll` | Submit valid CPS sample | `{ "cps": 5.2 }` | Status 200; response contains `ok`, `baseline_mean`, and `baseline_std` | Status 200 returned. Response contained `ok: true`, `baseline_mean`, and `baseline_std`. | Pass | `screenshots/AP-001.png` |
| API-002 | POST `/api/typing/enroll` | Submit multiple CPS samples | Run endpoint 3+ times with different CPS values | Baseline mean and standard deviation update | Status 200 returned after multiple enrollment requests. Baseline values updated and the response contained `baseline_mean` and `baseline_std`. | Pass |  |
| API-003 | POST `/api/typing/submit` | Submit CPS close to baseline | `{ "cps": 5.2 }` | Status 200; response contains `speed_score` between 0 and 1 | Status 200 returned. Response contained `cps: 5.2` and `speed_score: 0.9795582481730356`. | Pass | `screenshots/API-003.png` |
| API-004 | POST `/api/typing/submit` | Submit slow CPS | `{ "cps": 1.0 }` | Status 200; speed score is lower than normal typing score | Status 200 returned. Response contained `cps: 1.0` and `speed_score: 0.3681074801092302`, which was lower than the normal typing score. | Pass | `screenshots/API-004.png` |
| API-005 | POST `/api/typing/submit` | Submit fast CPS | `{ "cps": 20.0 }` | Status 200; speed score is lower than normal typing score | Status 200 returned. Response contained `cps: 20.0` and `speed_score: 0.0`, which was lower than the normal typing score. | Pass | `screenshots/API-005.png` |
| API-006 | POST `/api/face/enroll` | Enroll valid face image | `{ "image": "{{face_image_data_url}}" }` | Status 200; response contains `ok` and `message` | Request returned 400 Bad Request during execution because a confirmed valid base64 face image value was not available in Postman. | Blocked |  |
| API-007 | POST `/api/face/enroll` | Submit missing image | `{}` | Status 400; response contains `ok: false` and `message` | Status 400 returned. API rejected the request because no image data was provided. Response contained `ok: false` and an error message. | Pass |  |
| API-008 | POST `/api/face/score` | Score valid face image | `{ "image_data": "{{face_image_data_url}}" }` | Status 200; response contains `ok`, `face_score`, `is_match`, `message`, `processing_time`, and `audit_logged` | Test could not be completed because a confirmed valid base64 face image value was not available in Postman. | Blocked |  |
| API-009 | POST `/api/face/score` | Submit missing image data | `{}` | Status 400; response contains `ok: false` and message for missing/invalid image data | Status 400 returned. API rejected the request because image data was missing. Response contained `ok: false` and an error message. | Pass |  |
| API-010 | POST `/api/face/score` | Submit invalid image data | `{ "image_data": "not-base64" }` | Status 400; request is rejected safely | Status 400 returned. API rejected invalid image data safely without crashing. | Pass |  |
| API-011 | GET `/api/face/baseline` | Retrieve face baseline | No body | Status 200; response contains `ok` and `baseline` | Status 200 returned. Response contained a `baseline` object with face-quality metrics such as brightness statistics. | Pass | `screenshots/API-011.png` |
| API-012 | POST `/api/face/score-motion` | Submit valid multiple frames | `{ "frames": ["{{face_frame_1}}", "{{face_frame_2}}", "{{face_frame_3}}"] }` | Status 200; response contains `face_score`, `is_match`, `message`, `processing_time`, and `frames_processed` | Test could not be completed because confirmed valid base64 motion frame values were not available in Postman. | Blocked |  |
| API-013 | POST `/api/face/score-motion` | Submit one frame | `{ "frames": ["{{face_frame_1}}"] }` | Status 400; response states that more frames are required | Status 400 returned. Response contained `ok: false` and message `"Need at least 2 frames"`. | Pass | `screenshots/API-013.png` |
| API-014 | POST `/api/face/fallback` | Force face fallback | No body | Status 200; response contains `ok: true` and `fallback: true` | Status 200 returned. Response contained `ok: true` and `fallback: true`. | Pass | `screenshots/API-014.png` |
| API-015 | POST `/api/fuse` | Fuse after valid face and typing scores | No body; previous face/typing requests completed | Status 200; response contains `decision_score`, `allowed`, and `needs_step_up` | Status 200 returned. Response contained `decision_score: 0.8487025980203533`, `allowed: true`, and `needs_step_up: false`. | Pass | `screenshots/API-015.png` |
| API-016 | POST `/api/fuse` | Fuse after face fallback and normal typing | Run `/api/face/fallback`, then `/api/typing/submit`, then `/api/fuse` | Decision reflects low face score and current speed score | Status 200 returned after face fallback and typing submit were completed. Response returned a fusion decision safely using the fallback face score and current typing score. | Pass |  |
| API-017 | POST `/api/fuse` | Fuse with no prior face request in current session | Run `/api/fuse` without calling face score first | API returns JSON safely using default session values | Status 200 returned. API returned a JSON fusion decision safely using default session values. | Pass |  |
| API-018 | Protected API Routes | Request protected API without session cookie | Remove session cookie and call protected API endpoint | Request is not treated as authenticated | Request was not treated as authenticated. The application redirected/rendered the sign-in page instead of allowing protected API access. | Pass |  |