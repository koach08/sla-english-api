from fastapi import FastAPI
from routers.university import audio as university_audio

app = FastAPI(
    title="English Platform API",
    description="英語学習プラットフォーム API（大学向け + 商用）",
    version="0.1.0",
)

# --- 大学向けルーター ---
app.include_router(
    university_audio.router,
    prefix="/university/audio",
    tags=["university-audio"],
)

# --- 商用ルーター（将来追加） ---
# app.include_router(commercial_router, prefix="/commercial", ...)


@app.get("/")
def root():
    return {"status": "ok", "message": "English Platform API"}
