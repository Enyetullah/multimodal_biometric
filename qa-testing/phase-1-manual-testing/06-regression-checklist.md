# Regression Checklist - Phase 1 Manual Testing

Use this checklist after changing any code related to authentication, routing, database tables, face recognition, typing-speed scoring, settings, logs, or templates.

## Registration and Login

- [ ] Registration page loads.
- [ ] User can register with valid email, name, and password.
- [ ] Duplicate email registration is rejected.
- [ ] Invalid email format is rejected.
- [ ] Short password is rejected.
- [ ] Login page loads.
- [ ] Valid login succeeds.
- [ ] Invalid login is rejected.
- [ ] User session is created after valid login.
- [ ] User is redirected correctly after login.

## Protected Routes

- [ ] Dashboard requires verification.
- [ ] Typing page requires verification.
- [ ] Face page requires verification.
- [ ] Settings page requires verification.
- [ ] Logs page requires verification.
- [ ] User pending verification is redirected to fusion gate.

## Typing-Speed Testing

- [ ] Typing enrollment accepts valid CPS samples.
- [ ] Typing samples are saved.
- [ ] Baseline mean is calculated after enough samples.
- [ ] Baseline standard deviation is calculated after enough samples.
- [ ] Score is high when typing speed is close to baseline.
- [ ] Score is low when typing speed is far from baseline.
- [ ] No-baseline behavior is handled safely.
- [ ] Very slow typing is handled.
- [ ] Very fast typing is handled.

## Face Testing

- [ ] Face page loads.
- [ ] Face enrollment accepts valid webcam image.
- [ ] Face enrollment rejects missing image.
- [ ] Face enrollment status updates after samples.
- [ ] Face verification returns a score.
- [ ] Face verification returns match result.
- [ ] No-face input is rejected safely.
- [ ] Multiple-face input is rejected safely.
- [ ] Face-too-small input is rejected safely.
- [ ] Liveness result is recorded.
- [ ] Face audit row is created after verification attempt.

## Fusion Gate

- [ ] Fusion gate loads after login.
- [ ] Face score is stored in session after face verification.
- [ ] Speed score is stored in session after typing submission.
- [ ] Fusion uses face and speed when both are enabled.
- [ ] Fusion uses face only when speed is disabled.
- [ ] Fusion uses speed only when face is disabled.
- [ ] Fusion decision applies threshold correctly.
- [ ] User is allowed when decision score meets threshold.
- [ ] User is rejected or kept pending when decision score is below threshold.
- [ ] Suspicious behavior triggers step-up when applicable.

## Settings

- [ ] Settings page loads.
- [ ] Face enable/disable setting saves.
- [ ] Speed enable/disable setting saves.
- [ ] Alpha value saves.
- [ ] Beta value saves.
- [ ] Threshold value saves.
- [ ] Invalid values are rejected.
- [ ] Saved settings affect fusion decision.

## Logs and Audit

- [ ] Allowed authentication attempt appears in logs.
- [ ] Rejected authentication attempt appears in logs.
- [ ] Logs show face score.
- [ ] Logs show speed score.
- [ ] Logs show decision score.
- [ ] Logs show allowed status.
- [ ] Logs show step-up status.
- [ ] Face audit page loads.
- [ ] Face audit CSV downloads.
- [ ] Downloaded CSV contains expected columns.

## Usability

- [ ] Error messages are understandable.
- [ ] User knows what to do after failure.
- [ ] Face capture instructions are understandable.
- [ ] Typing instructions are understandable.
- [ ] Settings labels are understandable.
- [ ] Logs are readable enough for debugging.
