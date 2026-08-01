from typing import List
from backend.models.video_result import VideoResult
from backend.services.recommendation.rules import RECOMMENDATION_RULES
from backend.services.recommendation.llm_analyzer import LLMAnalyzer
from backend.services.recommendation.prompt_builder import build_recommendation_prompt

class RecommendationEngine:
    """
    Recommendation Engine dengan arsitektur 3 lapis:
    1. Data Collectors (sudah ada di pipeline)
    2. Rule Engine (logika inti)
    3. LLM Explanation (penyusun bahasa natural)
    """
    def __init__(self):
        self.llm_analyzer = LLMAnalyzer()

    def generate(self, video_result: VideoResult):
        # Lapis 2: Rule Engine (Logika inti yang konsisten)
        raw_recommendations = []
        for rule in RECOMMENDATION_RULES:
            if rule.condition(video_result):
                raw_recommendations.append(rule.message(video_result))
        
        # Lapis 3: LLM Explanation (Penyusun bahasa natural)
        # LLM memperkaya rekomendasi, bukan menentukan logika inti
        prompt = build_recommendation_prompt(
            video_result, 
            video_result.vision, 
            video_result.metadata
        )
        insight = self.llm_analyzer.analyze(prompt)
        
        return raw_recommendations, insight
