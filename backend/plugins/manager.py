import importlib
import yaml
import logging
from typing import Dict, Optional
from pathlib import Path
from backend.plugins.base import Plugin

logger = logging.getLogger(__name__)

class PluginManager:
    def __init__(self, manifest_path: str = "plugins.yaml"):
        self.manifest_path = manifest_path
        self._plugins: Dict[str, Plugin] = {}

    def load_plugins(self):
        if not Path(self.manifest_path).exists():
            logger.warning("Plugin manifest %s not found", self.manifest_path)
            return

        with open(self.manifest_path, "r") as f:
            config = yaml.safe_load(f)
        
        for plugin_cfg in config.get("plugins", []):
            if not plugin_cfg.get("enabled", True):
                continue
            try:
                module = importlib.import_module(plugin_cfg["module"])
                cls = getattr(module, plugin_cfg["class_name"])
                if issubclass(cls, Plugin):
                    plugin_instance = cls()
                    plugin_instance.setup()
                    self._plugins[plugin_cfg["name"]] = plugin_instance
                    logger.info("Loaded plugin: %s", plugin_cfg["name"])
            except Exception as e:
                logger.error("Failed to load plugin %s: %s", plugin_cfg["name"], e)

    def get_plugin(self, name: str) -> Optional[Plugin]:
        return self._plugins.get(name)

    @property
    def plugins(self) -> Dict[str, Plugin]:
        return self._plugins.copy()