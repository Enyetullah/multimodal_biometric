# API Bug Reports and Findings - Phase 2

## BUG-API-001: Non-Numeric CPS Input Does Not Return a Clean Validation Response

**Feature:** Typing-speed API  
**Endpoint:** `POST /api/typing/enroll` and `POST /api/typing/submit`  
**Severity:** Medium  
**Priority:** Medium  
**Status:** Confirmed  

### Description

The typing-speed endpoints should validate the submitted `cps` value before processing it. During API testing, non-numeric CPS input did not return a clean validation response.

The API should not crash or return an unclear server-side error when the user submits a value such as `"abc"` for typing speed.

### Steps to Reproduce

1. Log in with a valid test account.
2. Send a POST request to `/api/typing/enroll` or `/api/typing/submit`.
3. Use the request body:

```json
{
  "cps": "abc"
}
```

4. Review the response status code and response body.

### Expected Result

The API should return a clear 400-level validation response explaining that `cps` must be a numeric value.

Example expected response:

```json
{
  "ok": false,
  "message": "cps must be a numeric value"
}
```

### Actual Result

The API did not return a clean validation response for non-numeric CPS input.

### Impact

Invalid input is not handled clearly. This can make the API harder to debug and may cause inconsistent behavior when bad data is submitted from the frontend or from an API client.

### Suggested Fix

Validate the `cps` field before converting it to a float.

Recommended checks:

- Confirm that `cps` is present.
- Confirm that `cps` is numeric.
- Return a controlled 400 response if the value is missing or invalid.

---

## BUG-API-002: Negative CPS Values Are Not Clearly Rejected

**Feature:** Typing-speed API  
**Endpoint:** `POST /api/typing/enroll` and `POST /api/typing/submit`  
**Severity:** Low to Medium  
**Priority:** Medium  
**Status:** Needs Improvement  

### Description

The typing-speed API should reject unrealistic typing-speed values. During testing, negative CPS input was handled without crashing, but negative typing speed is not a valid real-world value.

Extremely high CPS values were handled safely by returning a very low score. However, negative values should be rejected through validation instead of being processed as normal input.

### Steps to Reproduce

1. Log in with a valid test account.
2. Send a POST request to `/api/typing/submit`.
3. Use the request body:

```json
{
  "cps": -5
}
```

4. Review the response.

### Expected Result

The API should reject negative CPS values with a clear 400-level validation response.

Example expected response:

```json
{
  "ok": false,
  "message": "cps must be greater than or equal to 0"
}
```

### Actual Result

The API handled the negative CPS value without crashing, but the input was not clearly rejected as invalid.

### Impact

Negative typing speed is not realistic input. Allowing it may create inaccurate scoring behavior and reduce confidence in the typing-speed validation logic.

### Suggested Fix

Add validation rules for minimum and maximum allowed CPS values.

Recommended checks:

- Reject values below 0.
- Optionally reject values above a realistic maximum threshold.
- Return a controlled 400 response for unrealistic values.

---

## BUG-API-003: Motion Frame Validation Could Not Be Fully Tested

**Feature:** Motion-based face verification  
**Endpoint:** `POST /api/face/score-motion`  
**Severity:** Medium  
**Priority:** Medium  
**Status:** Blocked  

### Description

The motion score endpoint correctly rejected a request with only one frame and returned the message `"Need at least 2 frames"`.

However, full testing with valid multi-frame image data could not be completed because valid base64 motion frame values were not available in Postman.

### Steps to Reproduce

1. Log in with a valid test account.
2. Send a POST request to `/api/face/score-motion`.
3. Submit only one frame:

```json
{
  "frames": ["{{face_frame_1}}"]
}
```

4. Review the response.

### Expected Result

The endpoint should reject requests with fewer than two frames and return a clear validation message.

### Actual Result

The endpoint returned 400 Bad Request with the message:

```text
Need at least 2 frames
```

Full validation with two or more real motion frames was not completed because valid base64 frame data was not available.

### Impact

The one-frame validation behavior works correctly. However, the complete motion-based verification flow still needs to be tested with real multi-frame data before the endpoint can be fully verified.

### Suggested Fix

Keep the current validation for fewer than two frames.

For future testing, prepare valid multi-frame image data so the complete motion verification flow can be tested through Postman.

---

## BUG-API-004: Static Image of Enrolled User May Pass Face Verification

**Feature:** Face verification / liveness detection  
**Endpoint:** `POST /api/face/score` and `POST /api/face/score-motion`  
**Severity:** High  
**Priority:** High  
**Status:** Confirmed from Phase 1 testing  

### Description

A static image of the enrolled user may be accepted as a valid face verification attempt. This means the system may verify visual similarity without sufficiently confirming that a live person is present.

This issue was confirmed during Phase 1 manual testing. It was not retested through Postman in Phase 2 because valid base64 face image data was not available.

### Steps to Reproduce

1. Enroll the genuine user's face.
2. Log in as the genuine user.
3. Submit a clear image/photo of the enrolled user during face verification.
4. Review the face score and match result.

### Expected Result

The system should reject the attempt because the live user is not physically present.

### Actual Result

The system failed to reject an image of the actual user during Phase 1 testing.

### Impact

This is a high-impact security issue because an attacker with access to a clear photo of the enrolled user may be able to bypass the face verification step.

### Suggested Fix

Add stronger liveness checks, such as:

- Blink detection
- Random head-movement prompts
- Challenge-response verification
- Stricter multi-frame motion validation
- Better detection of screen/photo replay attempts