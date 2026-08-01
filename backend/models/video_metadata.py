from pydantic import BaseModel, Field, ConfigDict

class VideoMetadata(BaseModel):
    model_config = ConfigDict(frozen=True)

    duration: float = Field(ge=0, description="Video duration in seconds")
    fps: float = Field(ge=0, description="Frames per second")
    width: int = Field(gt=0, description="Video width in pixels")
    height: int = Field(gt=0, description="Video height in pixels")
    frame_count: int = Field(ge=0, description="Total number of frames")

    location: str | None = None
    codec: str = "unknown"
    bitrate: int = Field(default=0, ge=0)
    orientation: str = "unknown"
    file_size: int = Field(default=0, ge=0)
    filename: str = ""
    extension: str = ""
    mime_type: str = ""

    @property
    def resolution(self) -> tuple[int, int]:
        return (self.width, self.height)

    @property
    def aspect_ratio(self) -> float:
        return self.width / self.height