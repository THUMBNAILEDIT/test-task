import os
from dotenv import load_dotenv


load_dotenv()

GOOGLE_API_KEY = os.environ["GOOGLE_API_KEY"]

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_TEST_KEY = os.environ["SUPABASE_TEST_KEY"]
SUPABASE_BUCKET = os.environ.get("SUPABASE_BUCKET", "generations")
SUPABASE_ANON_KEY = os.environ["SUPABASE_ANON_KEY"]
CLERK_JWKS_URL = os.environ["CLERK_JWKS_URL"]
CLERK_ISSUER = os.environ["CLERK_ISSUER"]