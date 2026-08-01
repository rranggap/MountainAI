import logging
from typing import Any
from backend.models.video_result import VideoResult
from backend.services.recommendation.llm_analyzer import LLMAnalyzer

logger = logging.getLogger(__name__)

from backend.services.analysis.context_builder import ContextBuilder
from backend.prompts.prompt_loader import PromptLoader

class AIInsightEngine:
    def __init__(self, llm_analyzer: LLMAnalyzer):
        self.llm = llm_analyzer
        self.context_builder = ContextBuilder()
        self.prompt_loader = PromptLoader()

    def generate_insight(self, video_result: VideoResult) -> str:
        logger.info("Generating AI insight for video: %s", video_result.metadata.filename)
        
        context = self.context_builder.build(video_result)
        template = self.prompt_loader.load("analysis_prompt.txt")
        prompt = template.format(context=context)
        
        return self.llm.analyze(prompt)
