import base64
import os
from typing import Optional, Dict, Any, List
from datetime import datetime

# Load environment variables from .env if present
from dotenv import load_dotenv
load_dotenv()

from supabase import create_client

# Try to get secrets from Streamlit Cloud first, fallback to .env
try:
    import streamlit as st
    if hasattr(st, 'secrets') and 'default' in st.secrets:
        SUPABASE_URL = st.secrets["default"].get("SUPABASE_URL")
        SUPABASE_KEY = st.secrets["default"].get("SUPABASE_KEY")
        SUPABASE_STORAGE_BUCKET = st.secrets["default"].get("SUPABASE_BUCKET")
    else:
        SUPABASE_URL = os.getenv("SUPABASE_URL")
        SUPABASE_KEY = os.getenv("SUPABASE_KEY")
        SUPABASE_STORAGE_BUCKET = os.getenv("SUPABASE_STORAGE_BUCKET")
except:
    # Fallback to environment variables
    SUPABASE_URL = os.getenv("SUPABASE_URL")
    SUPABASE_KEY = os.getenv("SUPABASE_KEY")
    SUPABASE_STORAGE_BUCKET = os.getenv("SUPABASE_STORAGE_BUCKET")


def init_supabase():
    if not SUPABASE_URL or not SUPABASE_KEY:
        return None
    return create_client(SUPABASE_URL, SUPABASE_KEY)


def insert_prediction(supabase, disease: str, confidence: float, timestamp: int, image_bytes: bytes, image_name: Optional[str] = None) -> Dict[str, Any]:
    """Insert a prediction row. If storage bucket is configured, upload the image and store URL. Otherwise store base64 in `image_b64` column.

    Expects a table named `predictions` with columns: id (auto), disease (text), confidence (float), timestamp (bigint), image_url (text), image_b64 (text)
    """
    if supabase is None:
        return {"error": "Supabase not configured"}

    image_url = None
    if SUPABASE_STORAGE_BUCKET:
        name = image_name or f"img_{timestamp}.jpg"
        # upload to storage
        try:
            res = supabase.storage.from_(SUPABASE_STORAGE_BUCKET).upload(name, image_bytes)
            if res and "Key" in res:
                image_url = f"{SUPABASE_URL}/storage/v1/object/public/{SUPABASE_STORAGE_BUCKET}/{name}"
        except Exception as e:
            print(f"Warning: Failed to upload to storage: {e}")
            image_url = None

    image_b64 = None if image_url else base64.b64encode(image_bytes).decode("utf-8")

    row = {
        "disease": disease,
        "confidence": confidence,
        "timestamp": timestamp,
        "image_url": image_url,
        "image_b64": image_b64,
    }

    try:
        result = supabase.table("predictions").insert(row).execute()
        return {"status": "ok", "row": row, "result": result}
    except Exception as e:
        error_msg = str(e)
        
        # Check if it's a table not found error
        if "PGRST204" in error_msg or "could not find" in error_msg.lower():
            return {
                "error": "Database table 'predictions' not found",
                "hint": "Please run the SQL script 'setup_supabase_table.sql' in your Supabase SQL Editor to create the required table.",
                "details": error_msg
            }
        
        return {"error": error_msg}


def get_history(supabase, limit: int = 50) -> List[Dict[str, Any]]:
    if supabase is None:
        return []
    try:
        data = supabase.table("predictions").select("*").order("timestamp", desc=True).limit(limit).execute()
        return data.data if hasattr(data, "data") else data
    except Exception:
        return []
