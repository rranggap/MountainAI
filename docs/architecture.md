# Vision Service Architecture

Modular design using Orchestrator pattern.
- **VideoAnalyzer**: Orchestrates extraction, analysis, and aggregation.
- **Services**: Specialized analyzers (Color, Motion, Scene, Quality).
- **Inference**: ML-based prediction using LightGBM.
- **Concurrency**: ThreadPoolExecutor for parallel feature extraction.