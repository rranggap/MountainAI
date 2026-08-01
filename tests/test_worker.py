import pytest
from backend.workers.celery_app import cleanup_temp_file

def test_cleanup_temp_file_success(mocker):
    """Memastikan callback menghapus video sementara dan merakit hasil dengan benar."""
    
    # Mocking interaksi dengan File System (Sistem Operasi)
    mocker.patch("os.path.exists", return_value=True)
    mock_remove = mocker.patch("os.remove")
    
    # Data palsu seolah-olah YOLO dan Whisper baru saja selesai
    mock_results = [
        {"status": "success", "result": {"boxes": 10}},   # Index 0: YOLO
        {"status": "success", "result": {"text": "Hi"}}   # Index 1: Whisper
    ]
    
    mock_video_path = "temp/uploads/story_hd_1080x1920.mp4"
    
    # Eksekusi fungsi callback
    response = cleanup_temp_file(mock_results, mock_video_path)
    
    # Validasi file benar-benar dihapus
    mock_remove.assert_called_once_with(mock_video_path)
    
    # Validasi rakitan respons
    assert response["status"] == "success"
    assert response["yolo_result"] == mock_results[0]
    assert response["whisper_result"] == mock_results[1]

def test_cleanup_temp_file_not_found(mocker):
    """Memastikan sistem tidak crash jika file sudah terlanjur terhapus (Idempotent)."""
    
    mocker.patch("os.path.exists", return_value=False)
    mock_remove = mocker.patch("os.remove")
    
    response = cleanup_temp_file([], "temp/uploads/missing_file.mp4")
    
    # os.remove TIDAK boleh dipanggil karena file tidak ada
    mock_remove.assert_not_called()
    assert response["status"] == "success"