# Automated Test Cases - Phase 3

| Test Case ID | Test File | Automated Test | Area | Expected Result | Status |
|---|---|---|---|---|---|
| PY-001 | `test_typing_api.py` | `test_typing_enroll_valid_sample_returns_baseline_fields` | Typing enrollment | Response returns status 200 with baseline fields. | Automated |
| PY-002 | `test_typing_api.py` | `test_typing_enroll_multiple_samples_updates_baseline` | Typing enrollment | Multiple samples update baseline mean and standard deviation. | Automated |
| PY-003 | `test_typing_api.py` | `test_typing_submit_returns_score_between_zero_and_one` | Typing scoring | Response returns CPS and speed score between 0 and 1. | Automated |
| PY-004 | `test_typing_api.py` | `test_slow_and_fast_cps_return_lower_scores_than_normal` | Typing scoring | Slow and fast CPS values return lower scores than normal CPS. | Automated |
| PY-005 | `test_typing_api.py` | `test_missing_cps_field_is_handled_without_crashing` | Negative typing input | Missing CPS does not crash the API. | Automated |
| PY-006 | `test_typing_api.py` | `test_non_numeric_cps_should_return_validation_error` | Negative typing input | Non-numeric CPS should return a 400 validation response. | Expected Failure |
| PY-007 | `test_typing_api.py` | `test_negative_cps_should_be_rejected` | Negative typing input | Negative CPS should be rejected. | Expected Failure |
| PY-008 | `test_typing_api.py` | `test_extremely_high_cps_returns_low_score` | Edge typing input | Extremely high CPS returns a very low score. | Automated |
| PY-009 | `test_face_api_negative.py` | `test_face_enroll_missing_image_rejected` | Face enrollment negative test | Missing image returns 400. | Automated |
| PY-010 | `test_face_api_negative.py` | `test_face_enroll_invalid_image_value_rejected_safely` | Face enrollment negative test | Invalid image value is rejected safely. | Automated |
| PY-011 | `test_face_api_negative.py` | `test_face_score_missing_image_data_rejected` | Face scoring negative test | Missing image data returns 400. | Automated |
| PY-012 | `test_face_api_negative.py` | `test_face_score_invalid_non_base64_data_rejected` | Face scoring negative test | Invalid non-base64 data returns 400. | Automated |
| PY-013 | `test_face_api_negative.py` | `test_face_baseline_returns_json_response` | Face baseline | Baseline endpoint returns JSON response. | Automated |
| PY-014 | `test_face_api_negative.py` | `test_face_motion_empty_frames_rejected` | Motion validation | Empty frames list returns 400. | Automated |
| PY-015 | `test_face_api_negative.py` | `test_face_motion_one_frame_rejected` | Motion validation | One frame returns 400 with message. | Automated |
| PY-016 | `test_face_api_negative.py` | `test_face_fallback_returns_expected_response` | Face fallback | Fallback endpoint returns `ok: true` and `fallback: true`. | Automated |
| PY-017 | `test_fusion_api.py` | `test_fuse_returns_json_with_default_session_values` | Fusion | Fusion returns JSON decision fields. | Automated |
| PY-018 | `test_fusion_api.py` | `test_fuse_after_typing_submit_returns_json_decision` | Fusion | Fusion works after typing score is submitted. | Automated |
| PY-019 | `test_fusion_api.py` | `test_fuse_after_face_fallback_and_typing_returns_json_decision` | Fusion | Fusion works after face fallback and typing submit. | Automated |
| PY-020 | `test_fusion_api.py` | `test_fuse_writes_auth_log_entry` | Logging | Fusion writes an auth log row. | Automated |
| PY-021 | `test_auth_protection.py` | `test_protected_api_without_session_redirects_to_login` | Authentication | Protected API redirects unauthenticated request to login. | Automated |
| PY-022 | `test_auth_protection.py` | `test_protected_api_with_invalid_session_is_not_authenticated` | Authentication | Fake session does not authenticate request. | Automated |
| PY-023 | `test_auth_protection.py` | `test_authenticated_client_can_access_protected_api` | Authentication | Authenticated client can access protected API. | Automated |
