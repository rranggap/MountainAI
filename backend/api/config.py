from fastapi import APIRouter

router = APIRouter(prefix="/config", tags=["config"])

AVAILABLE_MODELS = [
    "qwen3:8b",
    "qwen3:14b",
    "llama3",
    "gpt-oss",
    "minimax"
]

@router.get("/models")
async def get_models():
    return {"models": AVAILABLE_MODELS}