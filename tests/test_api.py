import pytest
from unittest.mock import patch

def test_analyze_video_endpoint_success(client, mocker, auth_headers):
    """Memastikan endpoint analisis berhasil memicu pipeline Celery."""
    
    # 1. MOCKING: Cegat pemanggilan Celery delay agar tidak benar-benar dieksekusi
    mock_yolo_delay = mocker.patch(
        "backend.api.routers.analysis.process_yolo_task.delay"
    )
    mock_whisper_delay = mocker.patch(
        "backend.api.routers.analysis.process_whisper_task.delay"
    )
    
    mock_yolo_delay.return_value.id = "test-yolo-task-id-123"
    mock_whisper_delay.return_value.id = "test-whisper-task-id-456"

    # 2. EKSEKUSI: Panggil API dengan simulasi file video
    test_video_filename = "test_video.mp4"
    try:
        with open(test_video_filename, "w") as f:
            f.write("dummy video content")
        
        with open(test_video_filename, "rb") as f:
            response = client.post(
                "/api/v1/analysis/analyze/video",
                headers=auth_headers,
                files={"file": (test_video_filename, f, "video/mp4")}
            )
    finally:
        import os
        if os.path.exists(test_video_filename):
            os.remove(test_video_filename)
    
    # 3. ASSERTION (Validasi)
    assert response.status_code == 200
    
    data = response.json()
    assert data["message"] == "Video analysis queued successfully"
    assert data["yolo_task_id"] == "test-yolo-task-id-123"
    assert data["whisper_task_id"] == "test-whisper-task-id-456"
    assert data["video_url"] == "s3://mountain-videos/mock-uuid.mp4"
    
    mock_yolo_delay.assert_called_once_with("s3://mountain-videos/mock-uuid.mp4")
    mock_whisper_delay.assert_called_once_with("s3://mountain-videos/mock-uuid.mp4")

def test_get_job_status(client, mocker):
    """Memastikan endpoint status pekerjaan mengembalikan format yang benar."""
    
    # Mocking objek AsyncResult milik Celery
    mock_async_result = mocker.patch("backend.api.routers.jobs.AsyncResult")
    mock_instance = mock_async_result.return_value
    mock_instance.status = "SUCCESS"
    mock_instance.ready.return_value = True
    mock_instance.result = {"pipeline": "completed"}
    
    response = client.get("/api/v1/jobs/test-workflow-id-999")
    
    assert response.status_code == 200
    data = response.json()
    assert data["task_id"] == "test-workflow-id-999"
    assert data["status"] == "SUCCESS"
    assert data["result"] == {"pipeline": "completed"}