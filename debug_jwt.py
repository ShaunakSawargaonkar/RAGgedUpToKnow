"""
This file is a debugging utility for JWT token validation.

It inspects token headers, claims, expiration, and verifies signatures against the Supabase JWT secret.

Methods: None (standalone CLI script).

Use: Helps diagnose JWT authentication issues by running from command line with a token.
"""

"""
Run this to diagnose your JWT issue:
    python debug_jwt.py <your_access_token>
"""
import sys
from jose import jwt, JWTError
from app.core.config import settings

token = sys.argv[1] if len(sys.argv) > 1 else input("Paste your access_token: ").strip()

# Step 1: decode header without verification
header = jwt.get_unverified_header(token)
print(f"\n[1] Token header: {header}")

# Step 2: decode claims without verification
claims = jwt.get_unverified_claims(token)
import datetime
exp = claims.get("exp")
if exp:
    exp_dt = datetime.datetime.utcfromtimestamp(exp)
    now = datetime.datetime.utcnow()
    print(f"[2] Expires at (UTC): {exp_dt}")
    print(f"    Current UTC:       {now}")
    print(f"    Expired?           {now > exp_dt}")

print(f"[3] Issuer (iss): {claims.get('iss')}")
print(f"    Subject (sub): {claims.get('sub')}")
print(f"    Role:          {claims.get('role')}")

# Step 3: try actual verification
print(f"\n[4] Trying to verify with secret (len={len(settings.supabase_jwt_secret)})...")
try:
    payload = jwt.decode(
        token,
        settings.supabase_jwt_secret,
        algorithms=["HS256"],
        options={"verify_aud": False, "verify_exp": False},  # skip exp to isolate issue
    )
    print("    ✓ Signature valid (secret matches)")
except JWTError as e:
    print(f"    ✗ Signature invalid: {e}")
    print("    → Your SUPABASE_JWT_SECRET in .env does not match the one used to sign this token.")
    print("    → Go to: Supabase Dashboard → Project Settings → API → JWT Settings → JWT Secret")

# Step 4: try with exp check
try:
    payload = jwt.decode(
        token,
        settings.supabase_jwt_secret,
        algorithms=["HS256"],
        options={"verify_aud": False, "verify_exp": True},
    )
    print("    ✓ Token fully valid (signature + expiry)")
except JWTError as e:
    print(f"    ✗ Full verification failed: {e}")
    print("    → Token is expired. Get a fresh token from Supabase.")
