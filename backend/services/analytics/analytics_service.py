import logging
from typing import Sequence, Protocol
from collections import Counter
from statistics import mean, StatisticsError
from ...models.analytics_summary import AnalyticsSummary
from ...models.video_result import VideoResult

logger = logging.getLogger(__name__)

class ScoreServiceProtocol(Protocol):
    def average(self, video_data_list: Sequence[VideoResult]) -> float:
        ...

class AnalyticsServiceError(Exception):
    """Base exception untuk AnalyticsService."""
    pass

class AnalyticsService:
    __slots__ = ("score_service",)

    def __init__(self, score_service: ScoreServiceProtocol):
        self.score_service = score_service

    def get_performance_insights(self, video_data_list: Sequence[VideoResult]) -> AnalyticsSummary:
        if not video_data_list:
            logger.warning("Data video kosong, tidak dapat menghasilkan insight.")
            return AnalyticsSummary(
                top_performing_format="N/A",
                optimal_duration_range="N/A",
                opening_strategy="N/A",
                insights=["Data tidak tersedia."]
            )

        try:
            logger.info("Memproses %d data video untuk insight.", len(video_data_list))

            avg_duration = self._get_average_duration(video_data_list)
            top_format = self._get_top_format(video_data_list)
            avg_hook = self._get_average_hook(video_data_list)
            avg_score = self._get_average_score(video_data_list)
            
            logger.debug(
                "avg_duration=%.2f avg_hook=%.2f avg_score=%.2f",
                avg_duration,
                avg_hook,
                avg_score,
            )
            logger.info("Insight berhasil dibuat untuk format: %s", top_format)
            
            return AnalyticsSummary(
                top_performing_format=top_format,
                optimal_duration_range=f"{avg_duration:.1f} detik",
                opening_strategy=f"Hook rata-rata: {avg_hook:.2f}",
                insights=[
                    f"Format paling populer: {top_format}",
                    f"Rata-rata durasi: {avg_duration:.1f} detik",
                    f"Skor hook rata-rata: {avg_hook:.2f}",
                    f"Skor rata-rata: {avg_score:.2f}"
                ]
            )
        except (ValueError, TypeError, StatisticsError) as e:
            logger.exception("Error saat memproses analytics: %s", e)
            raise AnalyticsServiceError(f"Gagal memproses insight: {e}") from e

    def _get_average_duration(self, video_data_list: Sequence[VideoResult]) -> float:
        return mean(v.metadata.duration for v in video_data_list)

    def _get_top_format(self, video_data_list: Sequence[VideoResult]) -> str:
        formats = Counter(v.metadata.extension or "unknown" for v in video_data_list)
        if not formats:
            raise ValueError("Gagal menentukan format terpopuler.")
        return formats.most_common(1)[0][0]

    def _get_average_hook(self, video_data_list: Sequence[VideoResult]) -> float:
        return mean(v.hook_score for v in video_data_list)

    def _get_average_score(self, video_data_list: Sequence[VideoResult]) -> float:
        return self.score_service.average(video_data_list)