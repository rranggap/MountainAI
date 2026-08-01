import logging
from typing import Type, Dict
from backend.ai.loaders.base_loader import BaseLoader

logger = logging.getLogger("mountainai.ai.factory")

class LoaderFactory:
    """
    Factory untuk mendaftarkan dan menginisialisasi loader AI secara terpusat.
    """
    _registry: Dict[str, Type[BaseLoader]] = {}

    @classmethod
    def register_loader(cls, model_type: str, loader_class: Type[BaseLoader]) -> None:
        """Mendaftarkan kelas loader baru ke dalam registry."""
        cls._registry[model_type] = loader_class
        logger.info("Loader AI berhasil didaftarkan untuk tipe: %s", model_type)

    @classmethod
    def create_loader(cls, model_type: str, model_path: str, device: str = "cuda") -> BaseLoader:
        """Membuat instance loader berdasarkan tipe yang diminta."""
        loader_cls = cls._registry.get(model_type)
        if not loader_cls:
            raise ValueError(f"Tipe model AI '{model_type}' tidak terdaftar di LoaderFactory.")
        
        return loader_cls(model_path=model_path, device=device)