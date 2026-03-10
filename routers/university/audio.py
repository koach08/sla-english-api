"""
大学向け Listening 音声エンドポイント
=====================================
元リポジトリ: utils/listening.py から Streamlit 非依存関数を移植
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field
from typing import Optional
from services.tts import generate_audio, generate_dialogue_audio
from services.listening import (
    parse_dialogue,
    DEMO_LISTENING,
    VOICES,
)

router = APIRouter()


# --- リクエスト / レスポンス モデル ---

class GenerateRequest(BaseModel):
    """音声生成リクエスト"""
    text: str = Field(..., min_length=1, max_length=5000, description="読み上げるテキスト")
    voice: str = Field("alloy", description="声の種類: alloy, nova, echo, shimmer, onyx, fable")
    is_dialogue: bool = Field(False, description="True なら会話形式（話者別に声を振り分け）")


class GenerateFromPromptRequest(BaseModel):
    """プロンプトからリスニング素材を生成するリクエスト"""
    prompt: str = Field(..., min_length=1, max_length=2000, description="リスニング素材の内容指示")
    level: str = Field("B1", description="CEFRレベル: A2, B1, B2, C1")
    duration: str = Field("short", description="長さ: short, medium, long")


# --- エンドポイント ---

@router.get("/demos")
def list_demos():
    """デモ用リスニング素材の一覧を返す"""
    demos = []
    for key, item in DEMO_LISTENING.items():
        demos.append({
            "id": key,
            "title": item["title"],
            "level": item["level"],
            "category": item["category"],
            "duration": item["duration"],
        })
    return {"items": demos}


@router.get("/demos/{demo_id}")
def get_demo(demo_id: str):
    """指定デモの全データ（スクリプト・設問含む）を返す"""
    if demo_id not in DEMO_LISTENING:
        raise HTTPException(status_code=404, detail="デモが見つかりません")
    return DEMO_LISTENING[demo_id]


@router.post("/generate", response_class=Response)
async def generate(req: GenerateRequest):
    """テキストから音声を生成して MP3 バイナリを返す

    - is_dialogue=False: 単一の声で読み上げ
    - is_dialogue=True:  「A: … / B: …」形式を話者別の声で読み上げ
    """
    if req.is_dialogue:
        audio = await generate_dialogue_audio(req.text)
    else:
        audio = await generate_audio(req.text, voice=req.voice)

    if audio is None:
        raise HTTPException(status_code=500, detail="音声生成に失敗しました")

    return Response(content=audio, media_type="audio/mpeg")


@router.post("/generate-from-prompt")
async def generate_from_prompt(req: GenerateFromPromptRequest):
    """プロンプトからリスニング素材（スクリプト + 設問）を生成する

    ※ OpenAI API キーが必要（将来実装）
    """
    # TODO: services/listening.py の generate_listening_from_prompt を呼ぶ
    raise HTTPException(
        status_code=501,
        detail="プロンプトからの生成は未実装です（OpenAI APIキー設定後に有効化）",
    )
