from abc import ABC, abstractmethod

class Plugin(ABC):
    def __init__(self):
        self.name: str = "Unknown"
        self.version: str = "0.0.0"
        self.author: str = "Unknown"

    @abstractmethod
    def setup(self) -> None:
        pass

    @abstractmethod
    def shutdown(self) -> None:
        pass