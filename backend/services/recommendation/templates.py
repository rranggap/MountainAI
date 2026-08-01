from typing import List

class RecommendationTemplates:
    @staticmethod
    def format_report(recommendations: List[str]) -> str:
        if not recommendations:
            return "Video sudah optimal!"
        
        report = "Rekomendasi Perbaikan:\n"
        for i, rec in enumerate(recommendations, 1):
            report += f"{i}. {rec}\n"
        return report