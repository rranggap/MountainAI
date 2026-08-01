import os
import pytest
from unittest.mock import MagicMock, patch
from backend.workers.celery_app import AICustomTask, process_yolo_task, process_whisper_task


def test_ai_custom_task_on_failure_cleanup():
    # Setup test file
    test_file = "temp_test_cleanup_file.mp4"
    with open(test_file, "w") as f:
        f.write("dummy content")
        
    assert os.path.exists(test_file)
    
    # Instantiate custom task
    task = AICustomTask()
    task.name = "process_yolo_task"
    
    # Run on_failure
    with patch("torch.cuda.is_available", return_value=True), \
         patch("torch.cuda.empty_cache") as mock_empty_cache, \
         patch("torch.cuda.ipc_collect"):
        task.on_failure(
            exc=ValueError("Fatal mock error"),
            task_id="mock_id_123",
            args=(test_file,),
            kwargs={},
            einfo=None
        )
        
        # Verify PyTorch CUDA cache is cleared
        mock_empty_cache.assert_called_once()
        
    # Verify the temporary file was cleaned up on failure
    assert not os.path.exists(test_file)
    if os.path.exists(test_file):
        os.remove(test_file)


    def test_process_yolo_task_transient_retry():
        # Setup mock for _yolo_loader and YOLOService
        with patch("backend.workers.celery_app._yolo_loader") as mock_yolo_loader, \
             patch("backend.services.vision.yolo_service.YOLOService") as mock_service_class, \
             patch("torch.cuda.is_available", return_value=True), \
             patch("torch.cuda.empty_cache") as mock_empty_cache:
            
            # Make detect raise a ConnectionError (transient error)
            mock_service = MagicMock()
            mock_service.detect.side_effect = ConnectionError("Transient network glitch")
            mock_service_class.return_value = mock_service
            
            # Mock retry method on the task
            task = process_yolo_task
            task.retry = MagicMock(side_effect=Exception("retry_called"))
            
            with pytest.raises(Exception, match="retry_called"):
                task("dummy_path.mp4")
                
            # Verify it cleared PyTorch cache before retrying
            mock_empty_cache.assert_called_once()
            # Verify retry was called
            task.retry.assert_called_once()
