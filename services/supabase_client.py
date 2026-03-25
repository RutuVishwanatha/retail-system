import os
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv(override=True)

url: str = os.environ.get("SUPABASE_URL", "")
key: str = os.environ.get("SUPABASE_KEY", "")

# Note: In a production app with custom auth we use the 'service key' as the SUPABASE_KEY
# to bypass RLS policies that deny public access.
supabase: Client = create_client(url, key)
