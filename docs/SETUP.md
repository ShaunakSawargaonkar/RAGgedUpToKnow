# External Service Setup

This guide walks through setting up all three external services required by the project.

---

## 1. Supabase (Database + Storage + Auth)

### Create a Project

1. Go to [supabase.com/dashboard](https://supabase.com/dashboard)
2. Click **New project** → choose a name, password, and region → **Create project**

### Run the Database Schema

1. Sidebar → **SQL Editor** → **New snippet**
2. Paste the contents of `supabase/schema.sql` → click **Run**
3. Verify: sidebar → **Table Editor** → you should see the `documents` table

The schema creates:
- A `documents` table with columns: `id`, `user_id`, `filename`, `storage_path`, `chunk_count`, `created_at`
- Row Level Security (RLS) policy so users can only access their own documents

### Create the Storage Bucket

1. Sidebar → **Storage** → **New bucket**
2. Name: `documents`
3. Toggle **Public** → **OFF**
4. Click **Save**

### Create a Test User

1. Sidebar → **Authentication** → **Users** tab
2. Click **Add user** → **Create new user**
3. Enter an email and password → **Create user**
4. Note the user's UUID from the users table (needed for `DEV_USER_ID`)

### Get Your Keys

Navigate to **Project Settings** (gear icon, bottom-left) → **API**:

| Key | Location | `.env` variable |
|---|---|---|
| Project URL | Top of the page | `SUPABASE_URL` |
| service_role secret | Under "Project API keys" → click Reveal | `SUPABASE_SERVICE_KEY` |
| JWT Secret | Scroll to "JWT Settings" → click Reveal | `SUPABASE_JWT_SECRET` |

> **Important:** Use the `service_role` key (not `anon`). It bypasses RLS so the backend can write on behalf of any authenticated user.

---

## 2. Pinecone (Vector Database)

### Create an Account

1. Go to [app.pinecone.io](https://app.pinecone.io) → sign up

### Create an Index

1. Sidebar → **Indexes** → **Create Index**
2. Configure:

| Field | Value |
|---|---|
| Index name | `rag-study` |
| Dimensions | `3072` |
| Metric | `Cosine` |
| Capacity mode | `Serverless` |
| Cloud | `AWS` |
| Region | `us-east-1` (or closest to you) |

3. Click **Create Index**

> **Critical:** The dimension must be **3072** to match the `gemini-embedding-001` model output.

### Get Your API Key

1. Sidebar → **API Keys**
2. Copy the **Default** key (starts with `pcsk_...`)

| Key | `.env` variable |
|---|---|
| Default API key | `PINECONE_API_KEY` |
| Index name | `PINECONE_INDEX_NAME` → `rag-study` |

---

## 3. Google AI / Gemini (LLM + Embeddings)

### Get an API Key

1. Go to [aistudio.google.com](https://aistudio.google.com)
2. Click **Get API key** → **Create API key**
3. Copy the key (starts with `AIza...`)

| Key | `.env` variable |
|---|---|
| API key | `GOOGLE_API_KEY` |

This single key is used for both:
- **Embeddings** — `gemini-embedding-001` (3072 dimensions)
- **LLM** — `gemini-2.0-flash` (answer generation)

---

## Final `.env` File

```env
# Supabase
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_SERVICE_KEY=eyJ...
SUPABASE_JWT_SECRET=your-jwt-secret

# Pinecone
PINECONE_API_KEY=pcsk_...
PINECONE_INDEX_NAME=rag-study

# Google / Gemini
GOOGLE_API_KEY=AIza...

# Dev only — set to a valid Supabase user UUID to skip JWT auth
# DEV_USER_ID=cddf81a2-a051-4be9-985f-be87e6ad2285
```

---

## Verification

Run the server and check health:

```bash
uvicorn app.main:app --reload
curl http://localhost:8000/health
# {"status":"healthy"}
```
