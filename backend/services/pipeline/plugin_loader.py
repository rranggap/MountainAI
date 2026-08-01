import importlib
import logging
from typing import List, Any
from backend.core.lifecycle.settings import settings

logger = logging.getLogger(__name__)

class PluginLoader:
    @staticmethod
    def load_plugins(plugin_names: List[str]) -> List[Any]:
        plugins = []
        for name in plugin_names:
            try:
                module = importlib.import_module(f"backend.plugins.{name}_plugin")
                plugin_class = getattr(module, f"{name.capitalize()}Plugin")
                plugins.append(plugin_class())
                logger.info("Plugin %s loaded successfully", name)
            except (ImportError, AttributeError) as e:
                logger.error("Failed to load plugin %s: %s", name, e)
        return plugins