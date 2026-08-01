from ..models.fyp_score import FYPScore
from ..models.video_analysis import VideoAnalysis

class AICoachService:
    def evaluate(self, analysis: VideoAnalysis) -> FYPScore:
        return FYPScore(
            total_score=86,
            hook=90,
            caption=84,
            opening=88,
            subtitle=79,
            audio=91,
            durasi=83,
            saran=[
                "Potong 5 detik pertama agar hook muncul lebih cepat.",
                "Tambahkan subtitle pada bagian sunrise.",
                "Akhiri dengan CTA berupa pertanyaan.",
                "Gunakan gaya santai sesuai preferensi Anda."
            ]
        )
