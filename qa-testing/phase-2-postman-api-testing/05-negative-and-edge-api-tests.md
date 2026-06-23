# Negative and Edge API Tests - Phase 2

These tests cover missing fields, invalid values, unrealistic data, authentication issues, and inconsistent request conditions.

| Test ID | Endpoint | Scenario | Request | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|---|
| NAPI-001 | POST `/api/typing/enroll` | Missing CPS field | `{}` | API handles missing value safely and does not crash | API returned a controlled response instead of crashing when the CPS field was missing. | Pass |  |
| NAPI-002 | POST `/api/typing/enroll` | Non-numeric CPS | `{ "cps": "abc" }` | API returns a validation error instead of crashing | API did not return a clean validation response for non-numeric CPS input. This input should be handled with clearer validation before processing. | Fail |  |
| NAPI-003 | POST `/api/typing/submit` | Negative CPS | `{ "cps": -5 }` | API rejects or safely handles invalid speed | API handled the negative CPS value without crashing, but this input should be rejected because typing speed cannot be negative. | Needs Improvement |  |
| NAPI-004 | POST `/api/typing/submit` | Extremely high CPS | `{ "cps": 999 }` | API rejects unrealistic speed or returns very low score | API handled the extremely high CPS value safely and returned a very low score. | Pass |  |
| NAPI-005 | POST `/api/face/enroll` | Missing image field | `{}` | Status 400; no image data message | API returned 400 Bad Request and rejected the request because no image data was provided. | Pass |  |
| NAPI-006 | POST `/api/face/enroll` | Invalid image value | `{ "image": "abc" }` | API rejects request safely | API rejected the invalid image value safely instead of enrolling unusable image data. | Pass |  |
| NAPI-007 | POST `/api/face/score` | Missing image data | `{}` | Status 400; missing/invalid image data message | API returned 400 Bad Request and rejected the request because image data was missing. | Pass |  |
| NAPI-008 | POST `/api/face/score` | Invalid non-base64 data | `{ "image_data": "abc" }` | Status 400; request rejected safely | API returned 400 Bad Request and rejected invalid non-base64 image data safely. | Pass |  |
| NAPI-009 | POST `/api/face/score-motion` | Empty frames list | `{ "frames": [] }` | Status 400; more frames required | API returned 400 Bad Request because the motion request did not include enough frames. | Pass |  |
| NAPI-010 | POST `/api/face/score-motion` | One frame only | `{ "frames": ["{{face_frame_1}}"] }` | Status 400; more frames required | API returned 400 Bad Request with the message `"Need at least 2 frames"`. | Pass |  |
| NAPI-011 | POST `/api/face/score-motion` | Two frames only | `{ "frames": ["{{face_frame_1}}", "{{face_frame_2}}"] }` | Endpoint handles frame count consistently | Test could not be completed because confirmed valid base64 motion frame values were not available in Postman. | Blocked |  |
| NAPI-012 | POST `/api/fuse` | Fuse before face or typing request | No body | API returns safe JSON using default session values | API returned a safe JSON fusion response using default session values. | Pass |  |
| NAPI-013 | Any protected API | Missing session cookie | Remove Cookie header | Request is not treated as authenticated | Request was not treated as authenticated. The application redirected/rendered the sign-in page instead of allowing protected API access. | Pass |  |
| NAPI-014 | Any protected API | Invalid session cookie | Use fake cookie | Request is not treated as authenticated | Request was not treated as authenticated when a fake session cookie was used. | Pass |  |
| NAPI-015 | POST `/api/face/score` | Static image of enrolled user | Submit image data from a photo of the enrolled user | API should reject if liveness is not sufficient | Static image testing could not be completed through Postman because confirmed valid face image data was not available. This case remains blocked for API testing and is tracked from manual testing. | Blocked |  |