# Phase 3 Overview - Pytest API Automation

## Project Name

Multimodal Biometric Authentication System

## Testing Phase

Phase 3: Automated API Testing with Pytest

## Objective

Automated API tests were added for backend authentication endpoints using Pytest and Flask's test client. The goal of this phase was to automate repeatable API checks that were previously tested manually through Postman.

The automated tests focus on API behavior that can be verified without webcam input or valid base64 face images.

## Scope

Automated test coverage includes:

- Typing-speed enrollment
- Typing-speed scoring
- Typing-score comparison for normal, slow, and fast CPS values
- Missing CPS handling
- Known CPS validation issues
- Missing and invalid face image requests
- Face baseline response
- Face fallback response
- Motion endpoint validation for empty and one-frame requests
- Fusion decision response
- Authentication protection for API routes
- Auth log creation after fusion

## Out of Scope

The following tests were not automated in this phase because they require valid image or webcam input:

- Valid face enrollment with a real image
- Valid face scoring with a real face image
- Valid multi-frame motion verification
- Static image replay testing through the API

These cases remain documented as blocked or manual/security-focused test areas.

## Test Tool

| Tool | Purpose |
|---|---|
| Pytest | Automated test execution |
| Flask test client | API request simulation inside the Flask app |
| Temporary SQLite database | Isolated test data during test execution |

## Phase 3 Status

Phase 3 adds automated regression coverage for the stable API areas of the project. Known validation issues are documented with `xfail` tests so they remain visible without breaking the full test run.
