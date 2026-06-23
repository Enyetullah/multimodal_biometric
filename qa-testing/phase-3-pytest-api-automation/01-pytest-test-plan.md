# Pytest API Automation Test Plan - Phase 3

## Objective

The objective of this test plan is to automate selected backend API checks using Pytest. These tests help verify that important API behavior continues to work after code changes.

## Test Approach

The tests use Flask's test client instead of running the application through a browser or Postman. Each test sends requests directly to the Flask API routes.

A temporary SQLite database is used during testing so the local development database is not modified.

## Test Categories

| Category | Description |
|---|---|
| Typing API tests | Validate typing enrollment and scoring behavior. |
| Negative input tests | Check missing, non-numeric, negative, and unrealistic CPS values. |
| Face API negative tests | Validate missing/invalid image handling without real image input. |
| Motion validation tests | Check empty and one-frame motion request validation. |
| Fusion tests | Validate fusion JSON response and auth log creation. |
| Authentication tests | Verify protected API routes require an authenticated session. |

## Test Data Strategy

The automated suite creates a test user inside a temporary SQLite database. The authenticated test client uses that user session to access protected API endpoints.

## Known Limitations

Valid face enrollment, valid face scoring, and valid motion verification are not automated in this phase because they require real base64 image data or webcam capture.

## Expected Result

Most automated tests should pass. Known validation issues are marked with `pytest.mark.xfail` so they are recorded as expected failures until the application validation logic is improved.
