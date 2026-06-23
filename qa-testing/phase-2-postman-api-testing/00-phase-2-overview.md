# Phase 2 Overview - API Testing with Postman

## Project

Multimodal Biometric Authentication System

## Purpose

This phase covers API testing for the authentication backend. The focus is on testing the JSON endpoints directly instead of only testing through the browser interface.

The API tests validate typing-speed enrollment, typing-speed scoring, face enrollment, face scoring, motion-based face verification, face fallback behavior, and final fusion decisions.

## Scope

| Area | Endpoint |
|---|---|
| Typing-speed enrollment | `POST /api/typing/enroll` |
| Typing-speed scoring | `POST /api/typing/submit` |
| Face enrollment | `POST /api/face/enroll` |
| Face scoring | `POST /api/face/score` |
| Face baseline retrieval | `GET /api/face/baseline` |
| Motion-based face scoring | `POST /api/face/score-motion` |
| Face fallback | `POST /api/face/fallback` |
| Fusion decision | `POST /api/fuse` |

## Testing Focus

- Valid request bodies
- Missing request fields
- Invalid request values
- Response status codes
- JSON response fields
- Authenticated API behavior
- Session-dependent authentication flow
- Score and decision values
- Error handling for face and typing requests

## Notes

Most API endpoints require a valid Flask login session. The session cookie must be added to Postman before running protected API requests.

The fusion endpoint depends on session values created by previous face and typing requests, so the collection should be run in the recommended order.
