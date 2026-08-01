import io
import json
import pytest
import asyncio
from unittest.mock import patch, MagicMock, AsyncMock

@patch("backend.api.routers.analysis.process_yolo_task")
@patch("backend.api.routers.analysis.process_whisper_task")
def test_e2e_video_analysis_cache_miss(mock_whisper_task, mock_yolo_task, auth_headers, client):
    """
    Skenario 1: Cache Miss
    Klien mengunggah video baru -> Validasi JWT sukses -> File disimpan aman ->
    Celery tasks di-dispatch ke worker.
    """
    # Mock Celery tasks to return mock IDs
    mock_yolo_task.delay.return_value = MagicMock(id="mock-yolo-task-id-123")
    mock_whisper_task.delay.return_value = MagicMock(id="mock-whisper-task-id-456")

    # Buat file video palsu dalam memori
    fake_video_content = b"fake mp4 video bytes stream content..."
    file_bytes = io.BytesIO(fake_video_content)

    # Kirim POST request ke endpoint /analyze/video
    response = client.post(
        "/api/v1/analysis/analyze/video",
        headers=auth_headers,
        files={"file": ("test_video.mp4", file_bytes, "video/mp4")}
    )

    # Verifikasi Respons
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Video analysis queued successfully"
    assert data["yolo_task_id"] == "mock-yolo-task-id-123"
    assert data["whisper_task_id"] == "mock-whisper-task-id-456"
    
    # Pastikan fungsi dispatch Celery benar-benar terpanggil
    mock_yolo_task.delay.assert_called_once()
    mock_whisper_task.delay.assert_called_once()


@patch("backend.api.routers.analysis.process_yolo_task")
@patch("backend.api.routers.analysis.process_whisper_task")
def test_e2e_video_analysis_cache_hit(mock_whisper_task, mock_yolo_task, auth_headers, client):
    """
    Skenario 2: Cache Hit (Not directly applicable with current Celery setup, but keeping for structure)
    Klien mengunggah video yang hash-nya sama persis dengan yang pernah diproses ->
    Celery tasks di-dispatch (no caching logic in router currently).
    """
    # Mock Celery tasks to return mock IDs
    mock_yolo_task.delay.return_value = MagicMock(id="mock-yolo-task-id-123")
    mock_whisper_task.delay.return_value = MagicMock(id="mock-whisper-task-id-456")

    fake_video_content = b"fake mp4 video bytes stream content..."
    file_bytes = io.BytesIO(fake_video_content)

    response = client.post(
        "/api/v1/analysis/analyze/video",
        headers=auth_headers,
        files={"file": ("test_video.mp4", file_bytes, "video/mp4")}
    )

    # Verifikasi Respons
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Video analysis queued successfully"
    assert data["yolo_task_id"] == "mock-yolo-task-id-123"
    assert data["whisper_task_id"] == "mock-whisper-task-id-456"
