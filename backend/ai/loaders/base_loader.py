from abc import ABC, abstractmethod
from typing import Any, Dict

class BaseLoader(ABC):
    """
    Abstract Base Class untuk seluruh model loader di MountainAI.
    Memastikan konsistensi antarmuka pemuatan model dan inferensi.
    """
    
    def __init__(self, model_path: str, device: str = "cuda"):
        self.model_path = model_path
        self.device = device
        self.model: Any = None

    @abstractmethod
    def load_model(self) -> None:
        """Memuat bobot model ke dalam memori (RAM / VRAM)."""
        pass

    @abstractmethod
    def predict(self, input_data: Any, **kwargs: Dict[str, Any]) -> Any:
        """Menjalankan inferensi berdasarkan input data."""
        pass
    
    @abstractmethod
    def unload_model(self) -> None:
        """Membersihkan memori GPU/RAM saat model tidak lagi digunakan."""
        pass