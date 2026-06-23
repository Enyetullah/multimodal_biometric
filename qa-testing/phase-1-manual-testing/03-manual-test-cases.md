# Manual Test Cases - Phase 1

## Status Key

| Status | Meaning |
|---|---|
| Pass | Actual result matched expected result |
| Fail | Actual result did not match expected result |
| Blocked | Could not test because of setup/dependency issue |
| Needs Improvement | Feature works but usability, reliability, or security concern exists |
| Not Run | Test case created but not executed yet |

## Manual Test Cases

| Test Case ID | Feature | Scenario | Preconditions | Test Steps | Expected Result | Actual Result | Status | Screenshot / Evidence |
|---|---|---|---|---|---|---|---|---|
| MT-001 | Registration | Register with valid email, name, and password | App is running | Open `/register`; enter valid email, name, password; submit form | Account is created and user is redirected successfully | Account Successfully Created | Pass | `register-success.png` |
| MT-002 | Registration | Register with duplicate email | Existing account already created | Open `/register`; enter same email as existing user; submit form | System prevents duplicate registration and shows error | System prevents duplicate registration | Pass | `duplicate-email-error.png` |
| MT-003 | Registration | Register with invalid email format | App is running | Open `/register`; enter invalid email; submit form | System shows validation error | System prevents registration of invalid email, however no validation error is shown | Fail | `` |
| MT-004 | Registration | Register with short password | App is running | Open `/register`; enter password shorter than required length; submit form | System shows validation error | System shows validation error | Pass | `` |
| MT-005 | Login | Login with valid credentials | User account exists | Open `/login`; enter valid email/password; submit form | User logs in and is redirected to fusion gate or dashboard depending on verification state | Taken to Fusion Gate | Pass | `login-success.png` |
| MT-006 | Login | Login with incorrect password | User account exists | Open `/login`; enter valid email and wrong password; submit form | System rejects login and shows invalid email/password message | Login rejected | Pass | `invalid-login-error.png` |
| MT-007 | Protected Route | Access dashboard without completing verification | User is logged in but pending verification | Login; try to open `/dashboard` before completing fusion verification | System redirects to `/fusion-gate` or asks user to complete biometric verification | Asks user to complete biometric verification first| Pass| `` |
| MT-008 | Typing Enrollment | Submit first typing-speed sample | User is logged in and verified | Open `/typing`; type naturally; submit sample | Typing CPS sample is saved | Typing Sample is enrolled| Pass | `` |
| MT-009 | Typing Enrollment | Create typing baseline after multiple samples | User has submitted at least 3 samples | Submit 3 or more typing samples; refresh typing page | Baseline mean and standard deviation are displayed or available | Baseline mean and standard deviation are displayed or available | Pass | `typing-baseline-created.png` |
| MT-010 | Typing Verification | Submit typing speed close to baseline | User has typing baseline | Complete typing check naturally; observe speed score | System returns a higher speed score because behavior is close to baseline | System returns a score which is close | Pass| `` |
| MT-011 | Typing Verification | Submit typing speed much slower than baseline | User has typing baseline | Complete typing check very slowly; observe speed score | System returns lower score | System returned a lower speed score when typing was much slower than the enrolled baseline. | Pass |  |
| MT-012 | Typing Verification | Submit typing speed much faster than baseline | User has typing baseline | Complete typing check very fast; observe speed score | System returns lower score | System returned a lower speed score when typing was much faster than the enrolled baseline. | Pass |  |
| MT-013 | Face Enrollment | Open face page before enrollment | User is logged in and verified | Open `/face` | System shows face enrollment status | Face page opened successfully and displayed the current face enrollment status. | Pass | `face-page-before-enrollment.png` |
| MT-014 | Face Enrollment | Enroll valid face sample | Webcam available | Open `/face`; capture face image; submit enrollment | System saves face sample and updates enrollment status | System successfully saved the face sample and updated the enrollment status. | Pass | `face-enrollment-success.png` |
| MT-015 | Face Enrollment | Enroll multiple face samples | Webcam available | Capture several face samples; observe enrollment status | System stores multiple samples and improves baseline once enough samples exist | System stored multiple face samples and updated the enrollment status after additional samples were captured. | Pass |  |
| MT-016 | Face Verification | Verify with enrolled face | User has face samples | Go to fusion gate; capture current face; submit verification | System returns face score and match result | System returned a face score and verification result for the enrolled user. | Pass | `face-verification-result.png` |
| MT-017 | Face Verification | Verify when no face is visible | Webcam available | Cover camera or move out of frame; submit face verification | System should return a safe error such as no face detected | System rejected the attempt safely and returned a no-face/verification error without crashing. | Pass |  |
| MT-018 | Face Verification | Verify with invalid/missing image | User is logged in | Submit face verification with empty or invalid image data | System rejects request and does not crash | System failed in rejecting an image of the actual user. | Fail |  |
| MT-019 | Fusion Gate | Face score and speed score both above threshold | User has face and typing baseline | Verify face successfully; type near baseline; submit fusion decision | System allows access | System allowed access when face score and typing-speed score met the required threshold. | Pass | `fusion-allowed.png` |
| MT-020 | Fusion Gate | Low face score but high speed score | User has typing baseline | Make face verification fail; type near baseline; submit fusion decision | System rejects or keeps user pending based on threshold | System rejected the attempt or kept verification pending because the face score was too low even though typing score was high. | Pass | |
| MT-021 | Fusion Gate | High face score but low typing score | User has face samples | Verify face successfully; type far from baseline; submit fusion decision | System either rejects or triggers step-up depending on settings | System handled the low typing-speed score by rejecting the attempt or triggering step-up verification based on the configured threshold. | Pass |  |
| MT-022 | Fusion Gate | Both face and typing scores low | User is logged in | Fail face verification; type far from baseline; submit fusion decision | System rejects access | System rejected access when both face score and typing-speed score were below the required threshold. | Pass |  |
| MT-023 | Step-up Verification | Suspicious behavior after physiological/face passes | User has step-up flow available | Pass face/physiological factor; submit suspicious behavior; observe response | System triggers step-up OTP or recovery verification | System triggered step-up verification when the primary factor passed but behavioral verification appeared suspicious. | Pass |  |
| MT-024 | Settings | Update alpha, beta, and threshold | User is verified | Open `/settings`; change alpha/beta/threshold; save | Settings are saved successfully | System saved the updated alpha, beta, and threshold settings successfully. | Pass | `settings-saved.png` |
| MT-025 | Settings | Disable face and use speed only | User is verified | Open `/settings`; disable face; save; run fusion | Fusion uses speed-only behavior | System used typing-speed verification when face verification was disabled. | Pass |  |
| MT-026 | Settings | Disable speed and use face only | User is verified | Open `/settings`; disable speed; save; run fusion | Fusion uses face-only behavior | System used face verification when typing-speed verification was disabled. | Pass |  |
| MT-027 | Auth Logs | Complete an allowed authentication attempt | User completes fusion successfully | Complete successful fusion; open `/logs` | Logs show face score, speed score, decision, allowed status, and step-up status | Logs displayed the successful authentication attempt with face score, speed score, decision score, allowed status, and step-up status. | Pass |  |
| MT-028 | Auth Logs | Complete a rejected authentication attempt | User attempts failed fusion | Complete rejected fusion; open `/logs` | Logs show rejected attempt with decision data | Logs displayed the rejected authentication attempt with decision data and allowed status marked as false. | Pass |  |

## Notes for Execution

When you run these tests, replace `To be filled during execution` with the actual observed result. Change `Not Run` to `Pass`, `Fail`, `Blocked`, or `Needs Improvement`.

If a test fails, create a matching entry in `05-bug-reports-and-qa-findings.md`.
