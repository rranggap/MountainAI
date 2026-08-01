import pytest
from fastapi.testclient import TestClient
from backend.api.main import create_app
from backend.database.database import Base, get_db
import asyncio
from unittest.mock import patch, MagicMock, PropertyMock
from sqlalchemy import text
from backend.models.user import User # Explicitly import User model
from backend.models.ai_insight import AIInsight
from backend.models.analysis_summary import AnalysisSummary
from backend.models.analytics_summary import AnalyticsSummary
from backend.models.audio_result import AudioResult
from backend.models.caption_result import CaptionResult
from backend.models.detected_object import DetectedObject
from backend.models.fyp_score import FYPScore
from backend.models.history import History
from backend.models.ocr_result import OCRResult
from backend.models.project import Project
from backend.models.recommendation_result import RecommendationResult
from backend.models.recommendation import Recommendation
from backend.models.template import Template
from backend.models.video_analysis import VideoAnalysis
from backend.models.video_cache_model import VideoCache
from backend.models.video_metadata import VideoMetadata
from backend.models.video_result import VideoResult
from backend.models.vision_result import VisionResult
from backend.models.whisper_result import WhisperResult
from backend.models.yolo_result import YOLODetectionResult



@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session")
def test_async_engine_fixture():
    """Fixture to provide a test-specific async engine for in-memory SQLite."""
    from backend.database.database import get_async_engine
    return get_async_engine("sqlite+aiosqlite:///:memory:")

@pytest.fixture(scope="session")
async def setup_database_for_test(test_async_engine_fixture):
    """Fixture to create and drop database tables for tests using the test engine."""
    import backend.models # Ensure all models are imported and registered with Base.metadata
    print(f"Tables known to Base.metadata before create_all: {list(Base.metadata.tables.keys())}")
    async with test_async_engine_fixture.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        print(f"Tables known to Base.metadata before create_all (after drop_all): {list(Base.metadata.tables.keys())}")
        await conn.run_sync(Base.metadata.create_all)
    print(f"Tables known to Base.metadata after create_all: {list(Base.metadata.tables.keys())}")
    async with test_async_engine_fixture.connect() as conn:
        result = await conn.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
        print(f"Tables in test database: {result.scalars().all()}")
    yield
    async with test_async_engine_fixture.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest.fixture(scope="session", autouse=True)
def mock_celery_app_and_backend():
    """
    Fixture to mock the Celery app and its backend during tests.
    This prevents Celery from trying to connect to a real Redis instance.
    """
    # Mock celery_app in backend.workers.celery_app
    with patch("backend.workers.celery_app.celery_app", autospec=True) as mock_celery_app_worker:
        # Mock the backend property of the Celery app
        mock_backend = MagicMock()
        mock_backend.client = MagicMock() # Mock the client attribute if it's accessed
        type(mock_celery_app_worker).backend = PropertyMock(return_value=mock_backend)

        # Mock the send_task method
        mock_celery_app_worker.send_task.return_value = MagicMock(id="mock-task-id")

        # Mock AsyncResult as well, as it's used in jobs.py
        with patch("celery.result.AsyncResult", autospec=True) as mock_async_result:
            mock_instance = MagicMock()
            mock_instance.status = "SUCCESS"
            mock_instance.ready.return_value = True
            mock_instance.result = {"status": "success", "result": "mocked data"}
            mock_async_result.return_value = mock_instance

            # Patch celery_app and its tasks at their source (backend.workers.celery_app)
            with patch("backend.workers.celery_app.process_yolo_task") as mock_yolo_task, \
                 patch("backend.workers.celery_app.process_whisper_task") as mock_whisper_task, \
                 patch("backend.workers.celery_app.cache_redis", autospec=True) as mock_cache_redis:
                mock_yolo_task.delay.return_value = MagicMock(id="mock-yolo-task-id")
                mock_whisper_task.delay.return_value = MagicMock(id="mock-whisper-task-id")

            # Patch celery_app and its tasks/redis_client in routers and services where they are imported
            with patch("backend.api.routers.jobs.celery_app", new=mock_celery_app_worker), \
                 patch("backend.services.pipeline.analysis_pipeline.celery_app", new=mock_celery_app_worker), \
                 patch("backend.api.routers.analysis.process_yolo_task", new=mock_yolo_task), \
                 patch("backend.api.routers.analysis.process_whisper_task", new=mock_whisper_task), \
                 patch("backend.api.routers.analysis.redis_client", new=mock_cache_redis), \
                 patch("backend.api.routers.analysis.upload_file_to_s3", return_value="s3://mountain-videos/mock-uuid.mp4"), \
                 patch("backend.core.storage.download_file_from_s3", return_value=None):
                yield mock_celery_app_worker, mock_async_result

@pytest.fixture
async def client(event_loop, test_async_engine_fixture, setup_database_for_test):
    """Fixture untuk menyediakan HTTP Client tiruan untuk FastAPI."""
    from backend.database.database import get_async_session_local, get_db
    from sqlalchemy.ext.asyncio import AsyncSession

    TestAsyncSessionLocal = get_async_session_local(test_async_engine_fixture)

    async def override_get_db():
        async with TestAsyncSessionLocal() as session:
            yield session

    app = create_app(get_db_override=override_get_db)
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client

@pytest.fixture
async def auth_headers(client):
    """Fixture untuk menghasilkan token JWT palsu / uji coba dan memasukkan user uji ke DB."""
    from backend.database.database import get_db
    from backend.models.user import User
    from backend.core.security import get_password_hash, create_access_token
    
    dependency_override = client.app.dependency_overrides.get(get_db)
    if dependency_override:
        async for session in dependency_override():
            user = User(id=999, username="testadmin", hashed_password=get_password_hash("testpass"), role="admin")
            await session.merge(user)
            await session.commit()
            
    token_data = {"sub": "999", "role": "admin"}
    token = create_access_token(subject=token_data["sub"], data=token_data)
    return {"Authorization": f"Bearer {token}"}
