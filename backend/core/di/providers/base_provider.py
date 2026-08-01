from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

class BaseProvider(ABC):
    @abstractmethod
    def initialize(self):
        pass

    @abstractmethod
    def shutdown(self):
        pass

    @abstractmethod
    def health(self) -> bool:
        pass

    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> Any:
        pass

    @abstractmethod
    def stream(self, prompt: str, **kwargs) -> Any:
        pass

    @abstractmethod
    def embedding(self, text: str) -> Any:
        pass

    @abstractmethod
    def vision(self, image: Any, prompt: str, **kwargs) -> Any:
        pass

    @abstractmethod
    def audio(self, audio_data: Any, **kwargs) -> Any:
        pass

    @abstractmethod
    def supports(self, feature: str) -> bool:
        pass