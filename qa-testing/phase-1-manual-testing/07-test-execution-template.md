# Manual Test Execution Template

Use this file when running a new manual testing session.

## Test Session Information

| Field | Value |
|---|---|
| Tester | Enyetullah Rahimullah |
| Date | YYYY-MM-DD |
| Application Version / Commit |  |
| Browser |  |
| Operating System |  |
| Database Reset Before Test? | Yes / No |
| Webcam Available? | Yes / No |
| Notes |  |

## Test Execution Table

| Test Case ID | Feature | Expected Result | Actual Result | Status | Screenshot | Bug ID |
|---|---|---|---|---|---|---|
| MT-001 | Registration | Account is created and user is redirected successfully |  | Not Run |  |  |
| MT-002 | Registration | System prevents duplicate registration and shows error |  | Not Run |  |  |
| MT-003 | Registration | System shows validation error |  | Not Run |  |  |
| MT-004 | Registration | System shows validation error |  | Not Run |  |  |
| MT-005 | Login | User logs in and is redirected to fusion gate or dashboard depending on verification state |  | Not Run |  |  |
| MT-006 | Login | System rejects login and shows invalid email/password message |  | Not Run |  |  |
| MT-007 | Protected Route | System redirects to `/fusion-gate` or asks user to complete biometric verification |  | Not Run |  |  |
| MT-008 | Typing Enrollment | Typing CPS sample is saved |  | Not Run |  |  |
| MT-009 | Typing Enrollment | Baseline mean and standard deviation are displayed or available |  | Not Run |  |  |
| MT-010 | Typing Verification | System returns a higher speed score because behavior is close to baseline |  | Not Run |  |  |
| MT-011 | Typing Verification | System returns lower score |  | Not Run |  |  |
| MT-012 | Typing Verification | System returns lower score |  | Not Run |  |  |
| MT-013 | Face Enrollment | System shows face enrollment status |  | Not Run |  |  |
| MT-014 | Face Enrollment | System saves face sample and updates enrollment status |  | Not Run |  |  |
| MT-015 | Face Enrollment | System stores multiple samples and improves baseline once enough samples exist |  | Not Run |  |  |
| MT-016 | Face Verification | System returns face score and match result |  | Not Run |  |  |
| MT-017 | Face Verification | System should return a safe error such as no face detected |  | Not Run |  |  |
| MT-018 | Face Verification | System rejects request and does not crash |  | Not Run |  |  |
| MT-019 | Fusion Gate | System allows access |  | Not Run |  |  |
| MT-020 | Fusion Gate | System rejects or keeps user pending based on threshold |  | Not Run |  |  |
| MT-021 | Fusion Gate | System either rejects or triggers step-up depending on settings |  | Not Run |  |  |
| MT-022 | Fusion Gate | System rejects access |  | Not Run |  |  |
| MT-023 | Step-up Verification | System triggers step-up OTP or recovery verification |  | Not Run |  |  |
| MT-024 | Settings | Settings are saved successfully |  | Not Run |  |  |
| MT-025 | Settings | Fusion uses speed-only behavior |  | Not Run |  |  |
| MT-026 | Settings | Fusion uses face-only behavior |  | Not Run |  |  |
| MT-027 | Auth Logs | Logs show face score, speed score, decision, allowed status, and step-up status |  | Not Run |  |  |
| MT-028 | Auth Logs | Logs show rejected attempt with decision data |  | Not Run |  |  |

## Defects Found

| Bug ID | Summary | Severity | Status |
|---|---|---|---|
|  |  |  |  |

## Test Session Summary

| Metric | Count |
|---|---:|
| Total Test Cases | 28 |
| Passed |  |
| Failed |  |
| Blocked |  |
| Needs Improvement |  |
| Not Run |  |

## Final Notes

Write a short summary of what worked, what failed, and what needs to be improved.
