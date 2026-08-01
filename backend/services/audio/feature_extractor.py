import librosa
import numpy as np
from typing import Final, Tuple
from numpy.typing import NDArray
from dataclasses import dataclass
from pathlib import Path
from backend.logging_config import logger

@dataclass(frozen=True, slots=True)
class AudioFeatures:
    rms: NDArray[np.float32]
    zcr: NDArray[np.float32]
    spectral_centroid: NDArray[np.float32]
    spectral_bandwidth: NDArray[np.float32]
    spectral_rolloff: NDArray[np.float32]
    chroma: NDArray[np.float32]
    spectral_contrast: NDArray[np.float32]
    mfcc: NDArray[np.float32]
    tempo: NDArray[np.float32]

    FEATURE_NAMES: Final[Tuple[str, ...]] = (
        "rms", "zcr", "spectral_centroid", "spectral_bandwidth", 
        "spectral_rolloff", "chroma", "spectral_contrast", "mfcc", "tempo"
    )

class AudioFeatureExtractor:
    """Extract low-level audio features using librosa."""
    
    SAMPLE_RATE: Final[int] = 22050
    N_MFCC: Final[int] = 13
    
    __slots__ = ()

    def extract(self, audio_path: str) -> AudioFeatures:
        """Extract comprehensive audio features."""
        try:
            y, sr = self._load_audio(audio_path)
            features = self._extract_features(y, sr)
            logger.info("Features extracted for: %s", audio_path)
            return features
        except Exception:
            logger.exception("Failed to extract features from: %s", audio_path)
            raise

    def _load_audio(self, audio_path: str) -> Tuple[NDArray[np.float32], int]:
        path = Path(audio_path)
        if not path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
        y, sr = librosa.load(audio_path, sr=self.SAMPLE_RATE)
        if y.size == 0:
            raise ValueError(f"Audio is empty: {audio_path}")
        return y.astype(np.float32), sr

    def _extract_features(self, y: NDArray[np.float32], sr: int) -> AudioFeatures:
        tempo_val = librosa.beat.tempo(y=y, sr=sr)
        tempo = np.array([tempo_val[0] if tempo_val.size > 0 else 0.0], dtype=np.float32)
        
        return AudioFeatures(
            rms=librosa.feature.rms(y=y).astype(np.float32),
            zcr=librosa.feature.zero_crossing_rate(y=y).astype(np.float32),
            spectral_centroid=librosa.feature.spectral_centroid(y=y, sr=sr).astype(np.float32),
            spectral_bandwidth=librosa.feature.spectral_bandwidth(y=y, sr=sr).astype(np.float32),
            spectral_rolloff=librosa.feature.spectral_rolloff(y=y, sr=sr).astype(np.float32),
            chroma=librosa.feature.chroma_stft(y=y, sr=sr).astype(np.float32),
            spectral_contrast=librosa.feature.spectral_contrast(y=y, sr=sr).astype(np.float32),
            mfcc=librosa.feature.mfcc(y=y, sr=sr, n_mfcc=self.N_MFCC).astype(np.float32),
            tempo=tempo
        )