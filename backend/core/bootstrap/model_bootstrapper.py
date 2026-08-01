from typing import Dict, Any
from backend.ai.loaders.loader_factory import LoaderFactory
from backend.ai.container import AIContainer

class ModelBootstrapper:
    @staticmethod
    def bootstrap(config: Dict[str, Any]):
        models = config.get("models", {})
        for model_name, settings in models.items():
            if settings.get("enabled", False):
                loader = LoaderFactory.create(model_name)
                model = loader.run()
                AIContainer.register_instance(type(model), model)
                print(f"Initialized {model_name}")
