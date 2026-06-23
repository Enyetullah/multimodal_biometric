# Known Limitations and Blocked Tests - Phase 3

## Image-Dependent Tests

The following tests were not automated because they require valid base64 image data or webcam-based capture:

| Area | Reason |
|---|---|
| Valid face enrollment | Requires a real base64 face image. |
| Valid face scoring | Requires a real base64 face image. |
| Valid motion scoring | Requires multiple valid base64 frame values. |
| Static image replay test | Requires controlled test image data. |

## Known Validation Issues

The following tests are included as expected failures:

| Test | Reason |
|---|---|
| Non-numeric CPS validation | The API should return a clean 400 response instead of an unclear error. |
| Negative CPS validation | Negative CPS should be rejected as invalid input. |

## Why Expected Failures Are Included

The expected-failure tests are kept in the automated suite because they document known issues. When the application is fixed, these tests can be changed from `xfail` to normal passing tests.

## Future Improvements

Future automation can be expanded by adding:

- Sample base64 face image fixtures
- Mocked face-recognition success responses
- Mocked motion-frame verification responses
- Static image replay tests using prepared test images
- Continuous integration with GitHub Actions
