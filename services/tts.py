"""
TTS（Text-to-Speech）サービス
==============================
Edge TTS を優先し、フォールバックとして OpenAI TTS を使う。
元リポジトリ utils/listening.py の generate_audio_with_openai / _generate_edge_tts_direct を移植。
"""

import asyncio
import os
import tempfile
from typing import Optional

from services.listening import parse_dialogue, get_voice_for_speaker

# Edge TTS → OpenAI TTS 声名マッピング
EDGE_VOICE_MAP = {
    "alloy": "en-US-JennyNeural",
    "nova": "en-US-JennyNeural",
    "shimmer": "en-GB-SoniaNeural",
    "echo": "en-US-GuyNeural",
    "onyx": "en-GB-RyanNeural",
    "fable": "en-AU-NatashaNeural",
}


async def _generate_edge_tts(text: str, voice_name: str = "en-US-JennyNeural") -> Optional[bytes]:
    """Edge TTS で音声生成（無料・APIキー不要）"""
    try:
        import edge_tts
    except ImportError:
        return None

    try:
        communicate = edge_tts.Communicate(text, voice_name, rate="+0%")
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
            tmp_path = tmp.name
        await communicate.save(tmp_path)
        with open(tmp_path, "rb") as f:
            data = f.read()
        os.unlink(tmp_path)
        return data
    except Exception:
        return None


async def _generate_openai_tts(text: str, voice: str = "alloy") -> Optional[bytes]:
    """OpenAI TTS で音声生成（APIキー必要）"""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        response = client.audio.speech.create(
            model="tts-1",
            voice=voice,
            input=text,
        )
        return response.content
    except Exception:
        return None


async def generate_audio(text: str, voice: str = "alloy") -> Optional[bytes]:
    """音声を生成する（Edge TTS 優先 → OpenAI TTS フォールバック）"""
    # Edge TTS を試す
    edge_voice = EDGE_VOICE_MAP.get(voice, "en-US-JennyNeural")
    audio = await _generate_edge_tts(text, edge_voice)
    if audio:
        return audio

    # フォールバック: OpenAI TTS
    return await _generate_openai_tts(text, voice)


async def generate_dialogue_audio(
    script: str,
    speakers_info: Optional[dict] = None,
) -> Optional[bytes]:
    """会話スクリプトを話者別の声で音声生成し、結合して返す"""
    # 話者→声のマッピングを構築
    voice_mapping: dict[str, str] = {}
    if speakers_info:
        for speaker, info in speakers_info.items():
            voice_mapping[speaker] = get_voice_for_speaker(speaker, info)
    else:
        voice_mapping = {
            "A": "nova",
            "B": "echo",
            "C": "shimmer",
            "D": "onyx",
            "narrator": "alloy",
        }

    parsed = parse_dialogue(script)
    if not parsed:
        return await generate_audio(script, voice_mapping.get("narrator", "alloy"))

    # 各パートを順番に音声生成
    audio_parts: list[bytes] = []
    for part in parsed:
        voice = voice_mapping.get(part["speaker"], "alloy")
        audio = await generate_audio(part["text"], voice=voice)
        if audio:
            audio_parts.append(audio)

    if not audio_parts:
        return None

    # MP3 バイナリを単純結合（連続再生できる）
    return b"".join(audio_parts)
