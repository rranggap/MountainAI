from backend.models.video_result import VideoResult
from backend.models.analysis_summary import AnalysisSummary

class SummaryGenerator:
    def generate(self, video_result: VideoResult) -> AnalysisSummary:
        """
        Menghasilkan ringkasan analisis akhir.
        """
        # Mock logic
        return AnalysisSummary(
            video_score=88.0,
            hook_score=78.0,
            editing_score=91.0,
            visual_score=86.0,
            recommendations=[
                "Tambahkan subtitle",
                "Percepat hook",
                "Tambah close-up",
                "Gunakan thumbnail frame 182",
                "Audio sudah sangat baik"
            ],
            fyp_potential="Potensi FYP tinggi"
        )