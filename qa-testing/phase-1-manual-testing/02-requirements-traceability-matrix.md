# Requirements Traceability Matrix

This matrix maps main project requirements/features to manual test cases. It helps show that the testing is connected to application behavior instead of being random.

| Requirement ID | Requirement / Feature | Related Test Cases | Status |
|---|---|---|---|
| REQ-001 | User can create an account with valid registration data | MT-001 | Covered |
| REQ-002 | System prevents duplicate email registration | MT-002 | Covered |
| REQ-003 | User can log in with valid credentials | MT-005 | Covered |
| REQ-004 | System rejects invalid login credentials | MT-006 | Covered |
| REQ-005 | Protected pages require completed authentication/verification | MT-007 | Covered |
| REQ-006 | User can enroll typing-speed samples | MT-008, MT-009 | Covered |
| REQ-007 | System calculates typing-speed baseline | MT-009 | Covered |
| REQ-008 | System scores current typing speed against baseline | MT-010, MT-011, MT-012 | Covered |
| REQ-009 | User can enroll face samples | MT-013, MT-014, MT-015 | Covered |
| REQ-010 | System can verify face and return score/match result | MT-016, MT-017, MT-018 | Covered |
| REQ-011 | System rejects invalid or missing face image data | MT-018 | Covered |
| REQ-012 | Fusion gate combines face and typing scores | MT-019, MT-020, MT-021, MT-022 | Covered |
| REQ-013 | System applies threshold to authentication decision | MT-019, MT-020, MT-021, MT-022 | Covered |
| REQ-014 | Suspicious behavior can trigger step-up verification | MT-023 | Covered |
| REQ-015 | User can update face/speed settings and thresholds | MT-024, MT-025, MT-026 | Covered |
| REQ-016 | Authentication attempts are logged | MT-027, MT-028 | Covered |
| REQ-017 | Face audit logs can be viewed/downloaded | MT-029, MT-030 | Covered |
| REQ-018 | System handles negative and edge-case behavior safely | NET-001 to NET-018 | Covered |
