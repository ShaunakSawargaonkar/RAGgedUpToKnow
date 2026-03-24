# Authentication & User Isolation

## Overview

The API uses **Supabase Auth** with **JWT tokens** (HS256). Every endpoint except `/health` requires a valid token. The `user_id` is extracted from the token's `sub` claim and is used to scope all data access.

---

## Production Mode

### Getting a Token

Users authenticate through Supabase Auth. The backend validates the JWT — it does not handle login/signup directly.

**Sign up a user (from your frontend or cURL):**
```bash
curl -X POST "https://<PROJECT_ID>.supabase.co/auth/v1/signup" \
  -H "apikey: <ANON_KEY>" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "securepassword"}'
```

**Sign in and get a token:**
```bash
curl -X POST "https://<PROJECT_ID>.supabase.co/auth/v1/token?grant_type=password" \
  -H "apikey: <ANON_KEY>" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "securepassword"}'
```

The response contains `access_token` — use this as the Bearer token.

> The `ANON_KEY` is the **anon / public** key from Supabase → Project Settings → API. It's different from the `service_role` key used by the backend.

### Using the Token

Include the token in every API request:

```bash
curl http://localhost:8000/documents/ \
  -H "Authorization: Bearer eyJhbGciOiJ..."
```

In the Swagger UI (`/docs`):
1. Click the **Authorize** button (top-right)
2. Paste the token (no `Bearer ` prefix, just the raw token)
3. Click **Authorize** → **Close**

### Token Expiry

Supabase tokens expire after **1 hour** by default. Get a fresh token by calling the sign-in endpoint again.

---

## Dev Mode

For local development, you can bypass JWT auth entirely.

### Setup

Add this to your `.env`:
```env
DEV_USER_ID=cddf81a2-a051-4be9-985f-be87e6ad2285
```

The value must be a **valid UUID** that exists in Supabase's `auth.users` table (because the `documents` table has a foreign key to it).

### How to Get Your User UUID

```bash
# Using the Supabase admin API via the service key:
python -c "
from app.core.clients import get_supabase
sb = get_supabase()
for u in sb.auth.admin.list_users():
    print(u.id, u.email)
"
```

Or find it in Supabase Dashboard → **Authentication** → **Users**.

### Behavior

When `DEV_USER_ID` is set:
- No `Authorization` header is required
- All requests are attributed to the dev user
- The Swagger UI lock icon disappears

### Going to Production

Remove `DEV_USER_ID` from `.env` (or leave it unset). JWT enforcement re-activates automatically.

---

## How Auth Code Works

The auth logic is in `app/api/deps.py`:

```python
async def get_current_user(credentials=Depends(_bearer)) -> str:
    # 1. If DEV_USER_ID is set, return it directly
    if _DEV_USER_ID:
        return _DEV_USER_ID

    # 2. Otherwise, decode and verify the JWT
    payload = jwt.decode(token, secret, algorithms=["HS256"])
    user_id = payload.get("sub")
    return user_id
```

This function is injected as a FastAPI dependency into every route:

```python
@router.post("/upload")
async def upload_document(
    file: UploadFile,
    user_id: str = Depends(get_current_user),  # ← injected here
):
```

The `user_id` is never accepted from the request body — it always comes from the verified JWT token or the dev override.

---

## Data Isolation

User data is isolated at every level:

| Layer | Mechanism |
|---|---|
| **API** | `user_id` extracted from JWT, never from request body |
| **PostgreSQL** | Row Level Security: `WHERE user_id = auth.uid()` |
| **Pinecone** | Per-document namespaces; ownership verified via PostgreSQL before query |
| **Supabase Storage** | Files stored under `{user_id}/{document_id}/` path |

Even if a user guesses another user's `document_id`, the PostgreSQL ownership check will reject the request before any Pinecone query runs.
