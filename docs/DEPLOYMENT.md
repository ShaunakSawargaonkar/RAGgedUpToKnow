# Deployment

## Local Development

```bash
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

---

## Docker

### Build and Run

```bash
docker build -t rag-study .
docker run -p 8000:8000 --env-file .env rag-study
```

### Dockerfile Breakdown

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

- Uses `python:3.12-slim` for a small image (~150 MB)
- Dependencies are installed before copying source code (Docker layer caching)
- Runs on port 8000

---

## Cloud Deployment Options

### Railway (Recommended for Simplicity)

1. Push your code to GitHub
2. Go to [railway.app](https://railway.app) → **New Project** → **Deploy from GitHub**
3. Select your repo
4. Railway auto-detects the Dockerfile
5. Add environment variables in the Railway dashboard (same as your `.env`)
6. Deploy — you get a public URL automatically

### Google Cloud Run

```bash
# Build and push
gcloud builds submit --tag gcr.io/PROJECT_ID/rag-study

# Deploy
gcloud run deploy rag-study \
  --image gcr.io/PROJECT_ID/rag-study \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars "SUPABASE_URL=...,SUPABASE_SERVICE_KEY=...,..."
```

### Render

1. Push your code to GitHub
2. Go to [render.com](https://render.com) → **New Web Service** → connect your repo
3. Render auto-detects the Dockerfile
4. Add environment variables in the Render dashboard
5. Deploy

### Fly.io

```bash
fly launch           # auto-detects Dockerfile
fly secrets set SUPABASE_URL=... SUPABASE_SERVICE_KEY=... ...
fly deploy
```

---

## Why Not Vercel?

Vercel is designed for frontend frameworks and serverless functions. It has limitations that make it unsuitable for this backend:

| Limitation | Impact |
|---|---|
| **50 MB function size limit** | LangChain + PyMuPDF + Pinecone exceed this |
| **10s / 60s execution timeout** | PDF processing + embedding can take longer |
| **No persistent filesystem** | Cannot store temp files during processing |
| **Cold starts** | Serverless functions have significant startup delay with large dependencies |

Use Vercel for a **frontend** (Next.js, React) that calls this API. Deploy the API separately on Railway, Cloud Run, Render, or Fly.io.

---

## Production Checklist

Before deploying to production:

- [ ] Remove `DEV_USER_ID` from environment variables
- [ ] Set `allow_origins` in CORS middleware to your frontend domain (not `*`)
- [ ] Verify `SUPABASE_SERVICE_KEY` is the service_role key (not anon)
- [ ] Ensure Pinecone index has **3072 dimensions** and uses **Cosine** metric
- [ ] Test JWT auth flow end-to-end with a real Supabase token
- [ ] Set up HTTPS (handled automatically by Railway/Cloud Run/Render)

---

## Environment Variables Reference

| Variable | Required | Description |
|---|---|---|
| `SUPABASE_URL` | Yes | Supabase project URL |
| `SUPABASE_SERVICE_KEY` | Yes | Supabase service_role secret |
| `SUPABASE_JWT_SECRET` | Yes | JWT secret for token verification |
| `PINECONE_API_KEY` | Yes | Pinecone API key |
| `PINECONE_INDEX_NAME` | Yes | Pinecone index name (default: `rag-study`) |
| `GOOGLE_API_KEY` | Yes | Google AI API key for Gemini + embeddings |
| `DEV_USER_ID` | No | UUID to bypass auth in development |
