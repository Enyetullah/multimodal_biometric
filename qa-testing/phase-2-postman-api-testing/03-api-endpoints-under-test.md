# API Endpoints Under Test

## Endpoint Summary

| Endpoint | Method | Authentication | Description |
|---|---|---|---|
| `/api/typing/enroll` | POST | Required | Stores typing CPS sample and returns baseline values |
| `/api/typing/submit` | POST | Required | Scores current typing speed and stores score in session |
| `/api/face/enroll` | POST | Required | Enrolls face image for the current user |
| `/api/face/score` | POST | Required | Scores face image and stores face result in session |
| `/api/face/baseline` | GET | Required | Returns stored face baseline metrics |
| `/api/face/score-motion` | POST | Required | Scores multiple face frames using motion analysis |
| `/api/face/fallback` | POST | Required | Sets face score to zero in session |
| `/api/fuse` | POST | Required | Calculates final authentication decision |

## POST /api/typing/enroll

### Request Body

```json
{
  "cps": 5.2
}
```

### Expected Response Fields

```json
{
  "ok": true,
  "baseline_mean": 5.2,
  "baseline_std": 0.0
}
```

## POST /api/typing/submit

### Request Body

```json
{
  "cps": 5.2
}
```

### Expected Response Fields

```json
{
  "speed_score": 1.0,
  "cps": 5.2
}
```

## POST /api/face/enroll

### Request Body

```json
{
  "image": "{{face_image_data_url}}"
}
```

### Expected Response Fields

```json
{
  "ok": true,
  "message": "Face enrolled"
}
```

## POST /api/face/score

### Request Body

```json
{
  "image_data": "{{face_image_data_url}}"
}
```

### Expected Response Fields

```json
{
  "ok": true,
  "face_score": 0.85,
  "is_match": true,
  "message": "Verified",
  "details": {},
  "processing_time": 0.12,
  "audit_logged": true
}
```

## GET /api/face/baseline

### Expected Response Fields

```json
{
  "ok": true,
  "baseline": {}
}
```

## POST /api/face/score-motion

### Request Body

```json
{
  "frames": [
    "{{face_frame_1}}",
    "{{face_frame_2}}",
    "{{face_frame_3}}"
  ]
}
```

### Expected Response Fields

```json
{
  "face_score": 0.85,
  "is_match": true,
  "message": "Verified",
  "processing_time": 0.20,
  "frames_processed": 3
}
```

## POST /api/face/fallback

### Request Body

No body required.

### Expected Response Fields

```json
{
  "ok": true,
  "fallback": true
}
```

## POST /api/fuse

### Request Body

No body required.

### Expected Response Fields

```json
{
  "decision_score": 0.72,
  "allowed": true,
  "needs_step_up": false
}
```

## Session Dependency

`/api/fuse` uses values already stored in the active session, including:

- `face_score`
- `speed_score`
- `ALPHA_FACE`
- `BETA_SPEED`
- `THRESHOLD`
- `enable_face`
- `enable_speed`
