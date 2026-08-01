import json
import re
from ...models.recommendation_result import RecommendationResult

def parse_recommendation_response(response_text: str, provider: str, model: str, latency: float, prompt: str) -> RecommendationResult:
    cleaned = response_text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?", "", cleaned)
        cleaned = cleaned.replace("```", "").strip()

    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if not match:
        raise ValueError("JSON tidak ditemukan")

    data = json.loads(match.group())
    return RecommendationResult(
        recommendations=data.get("recommendations", []),
        predicted_hook_score=float(data.get("predicted_hook_score", 0)),
        provider=provider,
        model=model,
        latency=latency,
        prompt=prompt
    )
