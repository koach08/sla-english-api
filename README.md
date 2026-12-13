# SLA English API - FastAPI Backend

英語学習プラットフォーム用 FastAPI バックエンドAPI。リスニング素材の管理・音声生成機能を提供します。

FastAPI backend for the SLA English learning platform. Provides listening material management and text-to-speech audio generation.

> Extracted from [language-learning-platform-Eng](https://github.com/koach08/language-learning-platform-Eng) (Streamlit app) as a standalone API service.

## Tech Stack

- **Framework**: [FastAPI](https://fastapi.tiangolo.com/) (Python)
- **TTS**: [Edge TTS](https://github.com/rany2/edge-tts) (free, no API key) + OpenAI TTS (optional fallback)
- **Database**: [Supabase](https://supabase.com/) (PostgreSQL)
- **Validation**: Pydantic v2

## Project Structure

```
english-platform-api/
├── main.py                         # FastAPI entrypoint
├── requirements.txt
├── .env.example                    # Environment variable template
├── routers/
│   ├── university/
│   │   └── audio.py                # Listening audio endpoints
│   └── commercial/                 # Commercial endpoints (future)
├── services/
│   ├── listening.py                # Listening business logic & demo data
│   └── tts.py                      # TTS (Edge TTS / OpenAI TTS)
└── db/
    ├── university.py               # Supabase connection
    └── commercial.py               # Commercial DB (future)
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Health check / ヘルスチェック |
| GET | `/university/audio/demos` | List demo materials / デモ素材一覧 |
| GET | `/university/audio/demos/{id}` | Demo detail (script & questions) / デモ詳細 |
| POST | `/university/audio/generate` | Text to speech (MP3) / テキスト→音声生成 |
| POST | `/university/audio/generate-from-prompt` | Prompt to material (not yet implemented) / 未実装 |

## Setup / セットアップ

```bash
# Clone the repository
git clone https://github.com/koach08/english-platform-api.git
cd english-platform-api

# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env and add your keys
```

## Run / 起動

```bash
uvicorn main:app --reload
```

API documentation: http://localhost:8000/docs

## Environment Variables / 環境変数

| Variable | Required | Description |
|----------|----------|-------------|
| `SUPABASE_URL` | Yes | Supabase project URL |
| `SUPABASE_SERVICE_ROLE_KEY` | Yes | Supabase service role key |
| `SUPABASE_ANON_KEY` | Yes | Supabase anonymous key |
| `OPENAI_API_KEY` | No | OpenAI API key (Edge TTS is used by default) |

## License / ライセンス

[AGPL-3.0](LICENSE). Copyright (C) 2026 koach08. See [CONTRIBUTING.md](CONTRIBUTING.md) to contribute.
Versions published earlier under the MIT License remain available under MIT.

AGPL-3.0 で公開しています。協力方法は [CONTRIBUTING.md](CONTRIBUTING.md) をご覧ください。以前 MIT で公開した版は、引き続き MIT で利用できます。
