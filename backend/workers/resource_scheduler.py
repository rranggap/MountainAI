from typing import List, Dict, Any, Optional
from backend.workers.worker import Worker
from backend.workers.task import Task

class ResourceScheduler:
    def score_worker(self, worker: Worker, task: Task) -> float:
        score = 0.0
        
        # 1. Model Affinity (High weight)
        if task.model_name in worker.loaded_models:
            score += 200.0 # Increased weight for strong affinity
        
        # 2. Worker Affinity (Sticky session for same model)
        if getattr(worker, 'last_model_loaded', None) == task.model_name:
            score += 50.0
        
        # 3. Resource Availability
        health = worker.health
        if health:
            # GPU Memory
            if task.requires_gpu:
                if health.gpu_free_mem > task.estimated_vram_needed:
                    score += 50.0
                else:
                    return -1.0 # Cannot fit
            
            # RAM & Disk IO
            score += (1.0 - health.ram_usage) * 20.0
            score += (1.0 - health.disk_io_usage) * 10.0
            
        # 3. NUMA/Locality (Placeholder for future)
        return score

    def select_best_worker(self, workers: List[Worker], task: Task, previous_worker_id: Optional[str] = None) -> Optional[Worker]:
        eligible = [w for w in workers if w._is_idle and w.capabilities.matches(task.requirements)]
        if not eligible:
            return None
            
        scored = [(w, self.score_worker(w, task)) for w in eligible]
        best_worker, best_score = max(scored, key=lambda x: x[1])
        
        # Hysteresis: If previous worker exists and is within 5% of best, keep it
        if previous_worker_id:
            prev_worker_entry = next((item for item in scored if item[0].worker_id == previous_worker_id), None)
            if prev_worker_entry:
                prev_worker, prev_score = prev_worker_entry
                if best_score <= prev_score * 1.05:
                    return prev_worker
            
        return best_worker
