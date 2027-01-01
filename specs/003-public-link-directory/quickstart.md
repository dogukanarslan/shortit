# Quickstart: Validate the Public Link Directory

## Prerequisites

- Docker Compose services are available, or the local Python environment is
  configured as described in the repository README.
- Database migrations have been applied.
- The service is running.
- At least one account can be registered and logged in.

## Manual validation

1. Register and log in as a user. Save the returned token.
2. Create a link without authentication using the existing public create
   operation. Record its short code.
3. Create a second link with `Authorization: Token <token>`. Record its short
   code.
4. Request `GET /api/links/` without an authorization header.
5. Confirm the response is `200 OK` and contains both links.
6. Confirm each entry contains `code`, `short_url`, `original_url`,
   `created_at`, and `creator`, as defined in
   [contracts/links-list.md](contracts/links-list.md).
7. Confirm the authenticated link names the logged-in username and the
   anonymous link has creator `Anonymous`.
8. Confirm entries are ordered newest first.
9. Repeat the request with no stored links in a clean environment and confirm
   the response is `[]` with `200 OK`.
10. Open each returned `short_url` and confirm it redirects to its matching
    `original_url`.
11. Submit an invalid URL through the existing create operation and confirm it
    fails without adding an entry to the public list.

## Scope checks

- Confirm no authentication is required for the public list.
- Confirm `GET /api/links/mine/` still returns only the authenticated user's
  links.
- Confirm link creation and redirect behavior remain unchanged.
- Confirm this feature does not add editing, deletion, or visibility controls.
