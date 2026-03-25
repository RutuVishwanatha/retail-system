import os
from dotenv import load_dotenv

# Before
old_key = os.environ.get('SUPABASE_KEY', 'NONE')
load_dotenv()
new_key = os.environ.get('SUPABASE_KEY', 'NONE')

print("Old key length:", len(old_key) if old_key != 'NONE' else 'NONE')
print("New key match:", old_key == new_key)

if 'SflK' in new_key:
    print("WARNING: STILL USING THE OLD SAMPLE KEY")
else:
    print("Good, using the new key.")

import traceback
from services.supabase_client import supabase

try:
    response = supabase.table('users').select('*').limit(1).execute()
    print("SUCCESS")
except Exception as e:
    print("Actual error:")
    traceback.print_exc()
