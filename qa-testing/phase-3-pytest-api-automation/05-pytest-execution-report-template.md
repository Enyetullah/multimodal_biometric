# Pytest Execution Report - Phase 3

## Test Session Information

| Field | Value |
|---|---|
| Tester | Enyetullah Rahimullah |
| Date | 2026-06-15 |
| Tool | Pytest |
| Test Command | `pytest -v` |
| Application Tested | Multimodal Biometric Authentication System |
| Test Database | Temporary SQLite database |
| Browser Required? | No |
| Postman Required? | No |
| Face Image Data Available? | No |

## Execution Summary

| Status | Count |
|---|---:|
| Passed | 21 |
| Failed | 2 |
| Expected Failed | 0 |
| Skipped | 0 |
| Errors | 0 |
| Total | 23 |

## Execution Notes

- Automated tests were executed using Flask's test client.
- Test data was created in a temporary SQLite database.
- Browser testing was not required for this phase.
- Postman was not required for this phase.
- Valid face-image tests were not included because reusable base64 image data was not available.
- The test suite successfully executed after the project import path issue was fixed.
- Two tests failed because they are known validation issues related to invalid typing-speed input.
- The failed tests should be tracked as API findings instead of being treated as test setup errors.

## Failed Tests

| Test Area | Issue | Related Bug ID | Status |
|---|---|---|---|
| Typing-speed validation | Non-numeric CPS input does not return a clean validation response | BUG-API-001 | Confirmed |
| Typing-speed validation | Negative CPS values are not clearly rejected | BUG-API-002 | Needs Improvement |

## Result Details

```text
21 passed, 2 failed
```

## Interpretation

The pytest automation setup is working correctly. The test suite was able to run against the Flask application using automated API tests.

Most automated tests passed, including typing enrollment, typing scoring, face negative-path handling, face fallback, fusion decision behavior, protected route behavior, and database/auth-log related checks.

The two failed tests are useful findings because they confirm validation weaknesses that were already identified during API testing:

- Non-numeric CPS input should return a clean 400-level validation response.
- Negative CPS values should be rejected as invalid input.

## Recommended Follow-Up

The two failed validation tests can either remain as documented failures or be marked with `pytest.mark.xfail` if the goal is to keep the automated test run clean while still tracking the known issues.

If they are marked as expected failures, the expected result would become:

```text
21 passed, 2 xfailed
```

In that case, the execution summary should be updated to:

| Status | Count |
|---|---:|
| Passed | 21 |
| Failed | 0 |
| Expected Failed | 2 |
| Skipped | 0 |
| Errors | 0 |
| Total | 23 |