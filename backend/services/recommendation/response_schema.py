import json

RECOMMENDATION_SCHEMA = {
    "summary": "string",
    "strengths": ["string"],
    "weaknesses": ["string"],
    "recommendations": ["string"],
    "predicted_hook_score": 0,
    "predicted_engagement_score": 0,
    "prediction_confidence": 0.0
}

def get_schema_json() -> str:
    return json.dumps(RECOMMENDATION_SCHEMA, indent=2)