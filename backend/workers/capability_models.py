from dataclasses import dataclass, field
from typing import List, Set

@dataclass
class WorkerCapability:
    gpu: bool = False
    vram_gb: float = 0.0
    supported_tasks: List[str] = field(default_factory=list)
    supported_models: List[str] = field(default_factory=list)
    
    # AI Metadata
    cuda_version: str = "0.0"
    compute_capability: str = "0.0"
    minimum_vram_gb: float = 0.0
    supported_precision: Set[str] = field(default_factory=lambda: {"fp32"})
    provider: str = "generic" # e.g., ollama, vllm, tensorrt, openai, claude
    numa_node: int = 0
    tensor_parallel: int = 1
    pipeline_parallel: int = 1
    supports_flash_attention: bool = True
    supports_bf16: bool = True
    supports_int8: bool = True
    supports_fp8: bool = False
    supports_lora: bool = True
    supports_embedding: bool = True
    supports_multimodal: bool = False
    supports_streaming: bool = True

    def matches(self, requirements: dict) -> bool:
        # Check tasks
        req_tasks = requirements.get("tasks", [])
        if not all(t in self.supported_tasks for t in req_tasks):
            return False
        
        # Check models
        req_models = requirements.get("models", [])
        if not all(m in self.supported_models for m in req_models):
            return False
            
        # Check GPU
        if requirements.get("gpu", False) and not self.gpu:
            return False
            
        # Check VRAM
        if requirements.get("min_vram_gb", 0.0) > self.vram_gb:
            return False
            
        # Check Precision
        req_precision = requirements.get("precision", "fp32")
        if req_precision not in self.supported_precision:
            return False
            
        # Check Provider
        req_provider = requirements.get("provider")
        if req_provider and req_provider != self.provider:
            return False
            
        return True