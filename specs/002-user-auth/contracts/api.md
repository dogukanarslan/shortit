# API Contract

Base URL: `http://localhost:8000` (paths relative to it).

## Endpoints

### 1) Register

- **Method**: `POST /api/auth/register/`
- **Auth**: none
- **Request body (JSON)**: `{"username": str, "password": str, "email": str}`
- **Response `201 Created`**:
  ```json
  {"id": 1, "username": "alice", "email": "alice@example.com"}
  ```
  (No password field.)
- **Errors**: `400` for missing fields, invalid email format, or duplicate username.

### 2) Login (obtain token)

- **Method**: `POST /api/auth/login/`
- **Auth**: none
- **Request body (JSON)**: `{"username": str, "password": str}`
- **Response `200 OK`**:
  ```json
  {"token": "<token>"}
  ```
- **Errors**: `400` for invalid credentials or missing fields.

### 3) Create short link (existing, behavior preserved)

- **Method**: `POST /api/links/`
- **Auth**: optional. Anonymous allowed; a valid `Authorization: Token <token>` header sets the link owner.
- **Request body (JSON)**: `{"url": "..."}` (absolute http/https URL)
- **Response `201 Created`**:
  ```json
  {"code": "...", "short_url": "http://localhost:8000/<code>/", "original_url": "..."}
  ```
  (Response shape unchanged.)
- **Errors**: `400` for invalid URL (validation, no link created).

### 4) List my links

- **Method**: `GET /api/links/mine/`
- **Auth**: required (`Authorization: Token <token>`)
- **Response `200 OK`**: JSON array of `{"code","short_url","original_url","created_at"}` for links owned by the current user, newest first.
- **Errors**: `401`/`403` when unauthenticated or token invalid.

## Auth details

- Token authentication: DRF `TokenAuthentication`; token is obtained from login and sent as `Authorization: Token <token>`.
- Register/login endpoints use default DRF authentication (none required there).

## General behavior

- Unknown short code -> `404` (existing).
- Invalid URL on create -> `400` (existing).
- Anonymous-created links have no owner and do not appear in any user's list.
