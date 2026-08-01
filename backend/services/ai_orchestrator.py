import os
from backend.services.ollama import generate_with_ollama as ask_ai
from .video_analyzer_service import VideoAnalyzerService
from .ai_coach_service import AICoachService
from .memory_service import MemoryService

class AIOrchestrator:
    def __init__(self):
        self.analyzer = VideoAnalyzerService()
        self.coach = AICoachService()
        self.memory = MemoryService()

    def process_video_workflow(self, video_path):
        # 1. OpenCV/YOLO/FFmpeg via VideoAnalyzer
        analysis = self.analyzer.analyze(video_path)
        
        # 2. AI Coach Evaluation
        feedback = self.coach.evaluate(analysis)
        
        # 3. Qwen 3 Generation (Caption/Hook) dengan Memory
        style_prompt = self.memory.get_style_prompt()
        prompt = f"{style_prompt}\n\nBuat caption dan hook berdasarkan analisis: {analysis['summary']}. Feedback: {feedback}"
        caption = ask_ai(prompt)
        
        # 4. Update Memory
        self.memory.update_style({"caption": caption})
        
        return {
            "analysis": analysis,
            "feedback": feedback,
            "caption": caption
        }
