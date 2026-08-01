# Vision Pipeline

1. **Frame Extraction**: `FrameExtractor` samples frames.
2. **Parallel Processing**: HSV/Edge histograms and blur scores computed in parallel.
3. **Metrics**: `VisionMetrics` dataclass aggregates frame data.
4. **Inference**: `ModelInference` predicts `SceneType`.