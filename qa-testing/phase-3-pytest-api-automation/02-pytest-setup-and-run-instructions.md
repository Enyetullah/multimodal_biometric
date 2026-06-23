# Pytest Setup and Run Instructions - Phase 3

## 1. Install Pytest

From the project root, run:

```bash
pip install pytest
```

If you are using a virtual environment, activate it first.

## 2. Add the Test Files

Place the test files in the project root under:

```text
tests/
```

Expected structure:

```text
your-project/
├── app.py
├── requirements.txt
├── tests/
│   ├── conftest.py
│   ├── test_typing_api.py
│   ├── test_face_api_negative.py
│   ├── test_fusion_api.py
│   └── test_auth_protection.py
└── qa-testing/
    └── phase-3-pytest-api-automation/
```

## 3. Run All Tests

From the project root, run:

```bash
pytest -v
```

## 4. Run One Test File

Example:

```bash
pytest -v tests/test_typing_api.py
```

## 5. Run One Test Function

Example:

```bash
pytest -v tests/test_typing_api.py::test_typing_submit_returns_score_between_zero_and_one
```

## 6. Expected Output

The test run should show mostly passed tests and a small number of expected failures marked as `xfailed`.

The `xfailed` tests represent known validation issues:

- Non-numeric CPS should return a controlled 400 response.
- Negative CPS should be rejected as invalid input.

## 7. Important Notes

- These tests use a temporary SQLite database.
- These tests do not use the real `data/app.sqlite` database.
- These tests do not require Postman.
- These tests do not require a browser session cookie.
- Valid face image testing is not included because no reliable base64 image test data is available.
