# Negative and Edge-Case Tests - Phase 1

These tests focus on invalid input, abnormal behavior, security concerns, and usability edge cases.

## Negative Test Cases

| Test ID | Feature | Negative / Edge Scenario | Steps | Expected Result | Status |
|---|---|---|---|---|---|
| NET-001 | Registration | Empty registration form | Submit registration form with blank fields | Validation errors should appear | Pass |
| NET-002 | Registration | Invalid email format | Enter invalid email such as `abc` | Email validation error should appear | Fail |
| NET-003 | Registration | Duplicate email | Register with email already in database | Duplicate account should be rejected | Pass |
| NET-004 | Login | Wrong password | Enter correct email but wrong password | Login should be rejected | Pass |
| NET-005 | Login | Nonexistent email | Enter email not in database | Login should be rejected | Pass |
| NET-006 | Protected Routes | Access dashboard before verification | Try `/dashboard` while pending verification | System should redirect to fusion gate | Pass|
| NET-007 | Typing | No typing baseline | Submit typing check before enough baseline samples exist | System should use neutral/default score or clear message | Pass |
| NET-008 | Typing | Very slow typing | Submit typing much slower than baseline | Score should be low | Pass |
| NET-009 | Typing | Very fast typing | Submit typing much faster than baseline | Score should be low | Pass |
| NET-010 | Face | No face in frame | Submit face verification when no face is visible | System should reject safely and not crash | Pass|
| NET-011 | Face | Multiple faces in frame | Submit image with multiple faces | System should reject safely | Pass |
| NET-012 | Face | Face too small | Move far from camera and submit | System should reject or ask user to move closer | Pass |
| NET-013 | Face | Invalid image data | Submit empty/invalid image | System should return clear error | Pass |
| NET-014 | Face Motion | Static image or no movement | Use motion verification with little/no movement | System should reject static image behavior | Pass for other users, Failed for same user |
| NET-015 | Face Motion | Too few frames | Submit fewer than 2 frames | System should reject  | Pass |
| NET-016 | Fusion | Low face score and high typing score | Fail face, type normally | System should reject if threshold not met | Pass |
| NET-017 | Fusion | High face score and low typing score | Pass face, type abnormally | System should reject or trigger step-up based on settings | Pass |
| NET-018 | Settings | Invalid threshold values | Try values below 0 or above 1 | System should reject invalid settings | Pass |

## Security-Focused Scenarios

| Scenario ID | Scenario | Risk Being Tested | Expected Result |
|---|---|---|---|
| SEC-001 | Impostor knows password but fails face verification | Password compromise | Face verification should prevent access |
| SEC-002 | Impostor observes typing speed and tries to mimic it | Behavioral mimicry | Typing-only may be weak; multimodal should still reject because face fails |
| SEC-003 | User types differently due to fatigue/distraction | False rejection risk | System should handle or document usability issue |
| SEC-004 | Face verification with no liveness confidence | Presentation/spoofing risk | System should reject or flag low confidence |
| SEC-005 | Authentication failure followed by logs review | Traceability | Failed attempt should be recorded in logs |


