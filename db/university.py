"""
大学向け Supabase データベース接続
===================================
元リポジトリ utils/database.py のパターンを踏襲（Streamlit依存を排除）
"""

import os
from typing import Optional

from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY", "")

# クライアントのシングルトンキャッシュ
_service_client = None
_anon_client = None


def get_client(use_service_role: bool = True):
    """Supabase クライアントを取得する（シングルトン）

    use_service_role=True  → service_role_key（サーバーサイド用）
    use_service_role=False → anon_key（クライアントサイド用）
    """
    global _service_client, _anon_client

    if not SUPABASE_URL:
        raise RuntimeError("SUPABASE_URL が設定されていません")

    from supabase import create_client

    if use_service_role:
        if not SUPABASE_SERVICE_KEY:
            raise RuntimeError("SUPABASE_SERVICE_ROLE_KEY が設定されていません")
        if _service_client is None:
            _service_client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)
        return _service_client
    else:
        if not SUPABASE_ANON_KEY:
            raise RuntimeError("SUPABASE_ANON_KEY が設定されていません")
        if _anon_client is None:
            _anon_client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
        return _anon_client


# --- ユーザー操作（スケルトン） ---

def get_user_by_email(email: str) -> Optional[dict]:
    """メールアドレスでユーザーを取得"""
    supabase = get_client()
    result = supabase.table("users").select("*").eq("email", email).execute()
    return result.data[0] if result.data else None


def create_user(email: str, name: str, role: str = "student") -> Optional[dict]:
    """新規ユーザーを作成"""
    supabase = get_client()
    user_data = {"email": email, "name": name, "role": role}
    result = supabase.table("users").insert(user_data).execute()
    return result.data[0] if result.data else None
