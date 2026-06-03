from supabase import create_client, Client
from app.config import settings

def get_supabase() -> Client:
    """
    FastAPI dependency to retrieve a Supabase client.
    Can be overridden in tests to mock database responses.
    """
    return create_client(settings.supabase_url, settings.supabase_key)

# Global client for convenience outside of request contexts
supabase: Client = get_supabase()
