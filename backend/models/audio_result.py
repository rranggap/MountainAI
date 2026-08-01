from pydantic import BaseModel, Field

class AudioResult(BaseModel):
    music_energy: float = Field(ge=0, le=1, description="Normalized energy level of background music")
    speech_ratio: float = Field(ge=0, le=1, description="Ratio of speech to total audio duration")
    silence_duration: float = Field(ge=0, description="Total duration of silence in seconds")
    noise_level: float = Field(ge=0, le=1, description="Background noise intensity")
    volume_consistency: float = Field(ge=0, le=1, description="Consistency of audio volume levels")