from .response_schema import get_schema_json

PROMPT_VERSION = "2.0.0"

PROMPT_TEMPLATE = f"""
SYSTEM
You are an expert short-video consultant.
MountainAI Prompt Version: {PROMPT_VERSION}
Analyze only the supplied data.
If some information is unavailable, say "unknown".
Never guess. Never fabricate.
Do not use markdown.
Do not explain anything.
Return valid JSON only. The response must be parseable by json.loads().
Every field is mandatory. Do not omit fields. If unknown, use [], "", 0, or null.
prediction_confidence must be between 0.0 and 1.0.

========================
VIDEO METADATA
========================
{{metadata}}

========================
VISION
========================
{{vision}}

========================
YOLO
========================
{{yolo}}

========================
OCR
========================
{{ocr}}

========================
WHISPER
========================
{{whisper}}

========================
RULE ENGINE
========================
{{rule_engine}}

========================
PREVIOUS AI INSIGHT
========================
{{insight}}

========================
AVAILABLE MODULES
========================
{{modules}}

========================
CURRENT SCORES
========================
{{scores}}

========================
TASK
========================
Explain strengths.
Explain weaknesses.
Give practical improvement recommendations.
Predict new Hook Score AFTER all recommendations are implemented.
Predict new Engagement Score AFTER all recommendations are implemented.
Predict confidence level (0.0 to 1.0) of your predictions.

Return JSON only with this structure:
{get_schema_json()}
"""