import importlib
import os
import pkgutil
from .base import BasePlugin

def load_plugins():
    plugins = {}
    plugins_dir = os.path.join(os.path.dirname(__file__))
    
    for _, name, _ in pkgutil.iter_modules([plugins_dir]):
        if name == "base" or name == "loader":
            continue
        module = importlib.import_module(f".{name}", package="backend.plugins")
        for attribute_name in dir(module):
            attribute = getattr(module, attribute_name)
            if isinstance(attribute, type) and issubclass(attribute, BasePlugin) and attribute is not BasePlugin:
                plugin = attribute()
                plugins[plugin.get_name()] = plugin
    return plugins