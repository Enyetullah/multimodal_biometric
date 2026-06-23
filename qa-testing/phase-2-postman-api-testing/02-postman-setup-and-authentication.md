# Postman Setup and Authentication

## 1. Start the Application

Run the Flask app locally:

```bash
python app.py
```

Open the application:

```text
http://localhost:5000
```

## 2. Log In From the Browser

Most API endpoints require an authenticated user session.

1. Open the app in the browser.
2. Log in using a test account.
3. Keep the browser session active.

## 3. Copy the Flask Session Cookie

In Chrome or Edge:

1. Right-click the page and select **Inspect**.
2. Open the **Application** tab.
3. Open **Cookies**.
4. Select `http://localhost:5000`.
5. Copy the value of the `session` cookie.

## 4. Add the Session Cookie to Postman

Import the environment file:

```text
postman/multimodal-auth-local.postman_environment.json
```

Paste the copied browser session value into:

```text
session_cookie
```

Authenticated requests use this header:

```text
Cookie: session={{session_cookie}}
```

## 5. Add Face Image Data

Face endpoints require a base64 image data URL.

Expected format:

```text
data:image/png;base64,iVBORw0KGgoAAAANSUhEUg...
```

Add the value to:

```text
face_image_data_url
```

For motion tests, add multiple frame values:

```text
face_frame_1
face_frame_2
face_frame_3
```

## 6. Recommended Run Order

Run the collection in this order:

1. `POST /api/typing/enroll`
2. `POST /api/typing/submit`
3. `POST /api/face/enroll`
4. `POST /api/face/score`
5. `GET /api/face/baseline`
6. `POST /api/face/score-motion`
7. `POST /api/face/fallback`
8. `POST /api/fuse`

## 7. Common Issue

If an API response returns HTML instead of JSON, the request is probably being redirected to the login page. Recopy the browser session cookie and update the Postman environment.
