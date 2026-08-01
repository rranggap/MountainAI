import logging
import time
from typing import List
from backend.ai.loaders.loader_factory import LoaderFactory
from backend.ai.registry.model_registry import ModelRegistry
from backend.core.lifecycle.settings import settings

logger = logging.getLogger(__name__)

def get_active_loader_names() -> List[str]:
    names = []
    if getattr(settings, "ENABLE_WHISPER", True):
        names.append("whisper")
    if getattr(settings, "ENABLE_YOLO", True):
        names.append("yolo")
    if getattr(settings, "ENABLE_OCR", True):
        names.append("easyocr")
    return names

def bootstrap():
    """Initialize and load all AI models."""
    logger.info("Starting AI models bootstrap...")
    start_time = time.perf_counter()
    
    loaded = 0
    failed = 0
    
    for loader_name in get_active_loader_names():
        try:
            loader = LoaderFactory.create(loader_name)
            logger.info("Loading model: %s", loader_name)
            loader.run()
            loaded += 1
        except Exception:
            logger.exception("Bootstrap failed for %s", loader_name)
            failed += 1
            
    elapsed = time.perf_counter() - start_time
    
    # Summary log
    status_map = ModelRegistry.get_all_status()
    summary = ", ".join(
        f"{name}({status.model_name}): {status.status.value}"
        for name, status in sorted(status_map.items())
    )
    
    logger.info(
        "Bootstrap finished in %.2fs. Loaded=%d, Failed=%d. Status: [%s]",
        elapsed, loaded, failed, summary
    )

def shutdown():
    """Release all AI models and resources."""
    import gc
    import torch
    logger.info("Shutting down AI models...")
    ModelRegistry.clear()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    gc.collect()
    logger.info("AI models shutdown complete.")
