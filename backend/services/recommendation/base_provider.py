from typing import Protocol, Any, runtime_checkable

@runtime_checkable
class BaseProvider(Protocol):
    @property
    def provider_name(self) -> str: ...

class ChatProvider(BaseProvider):
    async def chat(self, messages: list[dict[str, str]]) -> str: ...

class EmbeddingProvider(BaseProvider):
    async def embed(self, text: str) -> list[float]: ...

class VisionProvider(BaseProvider):
    async def analyze_image(self, image_data: bytes) -> dict[str, Any]: ...

class AudioProvider(BaseProvider):
    async def transcribe(self, audio_data: bytes) -> str: ...

class ImageProvider(BaseProvider):
    async def generate_image(self, prompt: str) -> bytes: ...

class ReasoningProvider(BaseProvider):
    async def reason(self, prompt: str) -> dict[str, Any]: ...