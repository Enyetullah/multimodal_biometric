# Bug Reports and QA Findings - Phase 1

This file documents defects, risks, and QA findings identified during manual testing and research evaluation.

## Severity and Priority Guide

| Severity | Meaning |
|---|---|
| High | Security or core functionality issue |
| Medium | Usability, reliability, or workflow issue |
| Low | Minor issue, confusing message, or improvement |

| Priority | Meaning |
|---|---|
| High | Should be fixed soon |
| Medium | Should be fixed when possible |
| Low | Nice-to-have improvement |

---

## BUG-001: Typing-Speed-Only Authentication Can Be Mimicked by an Informed Impostor

**Feature:** Typing-speed verification  
**Severity:** High  
**Priority:** High  
**Status:** Confirmed QA Finding  

### Description

Typing-speed-only authentication can be vulnerable when an impostor observes the genuine user's typing behavior and then attempts to mimic that typing speed.

### Steps to Reproduce

1. Enroll a genuine user's typing-speed baseline.
2. Allow another user to observe the genuine user's typing pace.
3. Have the second user attempt typing-speed verification using a similar pace.
4. Compare the result against the expected rejection behavior.

### Expected Result

The system should reject the impostor.

### Actual Result

In the research evaluation, typing-speed-only authentication had a 20% false acceptance rate in the informed impostor scenario.

### Impact

Typing speed should not be used as the only biometric factor for high-security authentication.

### Suggested Fix

Use typing-speed analysis as a supporting signal inside multimodal authentication. Keep face verification enabled and consider adding richer behavioral features such as dwell time, flight time, mouse movement, and anomaly detection.

---

## BUG-002: Genuine Users May Be Rejected Due to Natural Typing-Speed Variation

**Feature:** Typing-speed verification  
**Severity:** Medium  
**Priority:** Medium  
**Status:** Confirmed QA Finding  

### Description

A genuine user may be rejected if their typing speed changes because of fatigue, distraction, careful typing, or unfamiliarity with the interface.

### Steps to Reproduce

1. Enroll the user's typing-speed baseline.
2. Authenticate while typing much slower or faster than usual.
3. Observe the returned speed score and authentication decision.

### Expected Result

The system should accept genuine users when behavior is reasonably close to their normal baseline or allow recovery through retry/step-up.

### Actual Result

Research evaluation showed a 20% false rejection rate for configurations using typing-speed verification.

### Impact

False rejections can frustrate legitimate users and reduce usability.

### Suggested Fix

Collect more baseline samples, allow retries, use adaptive thresholds, and trigger step-up verification instead of immediately blocking the user.

---

## BUG-003: Face Verification Needs Strong Liveness Handling for Spoofing Resistance

**Feature:** Face verification / liveness detection  
**Severity:** Medium  
**Priority:** Medium  
**Status:** Known Limitation  

### Description

Face verification depends on image quality, liveness confidence, and face matching. The project includes liveness and audit logging, but advanced spoofing attacks such as high-quality printed photos, deepfake videos, or 3D masks require stronger testing.

### Steps to Reproduce

1. Enroll the genuine user's face.
2. Attempt verification using non-live or spoof-like input.
3. Observe whether liveness checks and face score reject the attempt.

### Expected Result

The system should reject spoofed or low-confidence face input.

### Actual Result

Basic liveness/quality checks exist, but advanced presentation attacks are outside the current Phase 1 test scope.

### Impact

A production authentication system would require stronger anti-spoofing validation.

### Suggested Fix

Add challenge-response liveness checks, blink detection, head movement prompts, depth sensing, or stronger anti-spoofing models.

---

## BUG-004: Fusion Failure Reason May Need Clearer User Explanation

**Feature:** Fusion gate / user experience  
**Severity:** Low to Medium  
**Priority:** Medium  
**Status:** Improvement Recommendation  

### Description

When authentication fails, the user may not know whether the failure was caused by face score, typing-speed score, liveness confidence, or threshold settings.

### Steps to Reproduce

1. Complete an authentication attempt with low face score or low typing score.
2. Observe the displayed failure message.

### Expected Result

The system should explain the failure clearly without exposing sensitive security details.

### Actual Result

To be confirmed during manual execution.

### Impact

Unclear messages may confuse users and make debugging harder.

### Suggested Fix

Show safe user-facing messages such as:

- "Face verification failed. Please try again in better lighting."
- "Typing behavior was different from your normal pattern. Please retry or complete step-up verification."
- "Authentication did not meet the required threshold."

---

## BUG-005: Webcam or Face Recognition Dependency May Block Face Testing

**Feature:** Face enrollment / verification  
**Severity:** Medium  
**Priority:** Medium  
**Status:** Environment Risk  

### Description

Face testing depends on local webcam access and face recognition dependencies. If the camera or dependencies fail, testers may be blocked from executing face-related tests.

### Steps to Reproduce

1. Run the application in an environment without webcam access or missing face recognition dependencies.
2. Attempt to open face enrollment or verification.

### Expected Result

The system should show a clear message that face recognition is unavailable.

### Actual Result

To be confirmed during manual execution.

### Impact

Face testing and user workflows may be blocked.

### Suggested Fix

Provide clearer setup instructions and fallback behavior when face recognition is unavailable.

---

## BUG-006: Face Verification Accepts Static Image of Enrolled User

**Feature:** Face verification / liveness detection  
**Severity:** High  
**Priority:** High  
**Status:** Confirmed Bug  

### Description

The face verification system may accept a static image or photo of the enrolled user even when the real user is not physically present. This means an impostor could potentially present a picture of the user to the camera and pass face verification.

### Steps to Reproduce

1. Enroll the genuine user's face in the system.
2. Log in using the genuine user's account credentials.
3. When face verification starts, present a clear photo/image of the enrolled user to the webcam.
4. Submit the face verification attempt.
5. Observe whether the system accepts the image as a valid face match.

### Expected Result

The system should reject the attempt because the real live user is not present. Face verification should require liveness confirmation, not just visual similarity.

### Actual Result

The system accepted the static image of the enrolled user and allowed the face verification step to pass.

### Impact

This is a security risk because an attacker with access to the user's photo could bypass face verification. This weakens the authentication system and shows that the current liveness detection is not strong enough to fully prevent presentation attacks.

### Suggested Fix

Improve liveness detection by adding stronger anti-spoofing checks, such as:

- Blink detection
- Head movement challenge
- Random challenge-response prompts
- Multi-frame motion analysis
- Texture and screen-reflection detection
- Depth-based detection if supported
- Rejecting static images with no natural movement

### QA Notes

This bug shows the importance of negative and security testing. The face recognition system may correctly identify the enrolled user's face, but it also needs to verify that the face belongs to a live person physically present in front of the camera.
