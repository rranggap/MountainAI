import asyncio
import heapq
from typing import Dict, List, Optional, Tuple
from backend.workers.worker_snapshot import WorkerSnapshot

class WorkerPriorityQueue:
    def __init__(self):
        self._heap: List[Tuple[float, int, WorkerSnapshot]] = []  # (-score, version_at_insert, snapshot)
        self._current_versions: Dict[str, int] = {}  # worker_id -> latest version
        self._lock = asyncio.Lock()

    async def update_worker(self, score: float, snapshot: WorkerSnapshot, version: int):
        """Update or add a worker to the priority queue.
        
        Old heap entries become stale automatically — they are discarded
        on peek/pop when their version doesn't match _current_versions.
        """
        async with self._lock:
            wid = str(snapshot.worker_id)
            self._current_versions[wid] = version
            heapq.heappush(self._heap, (-score, version, snapshot))

    async def peek_best(self, requirements: dict = None) -> Optional[WorkerSnapshot]:
        """Get the best worker matching requirements.
        
        Discards stale entries whose version doesn't match the current
        version tracked in _current_versions.
        """
        async with self._lock:
            skipped = []
            best = None
            
            while self._heap:
                neg_score, version, snapshot = heapq.heappop(self._heap)
                wid = str(snapshot.worker_id)
                
                # Stale entry: version doesn't match current
                current_ver = self._current_versions.get(wid)
                if current_ver is None or version != current_ver:
                    continue  # discard
                
                # Check capability requirements
                if requirements and not snapshot.capability.matches(requirements):
                    skipped.append((neg_score, version, snapshot))
                    continue
                
                best = snapshot
                # Put the matched entry back
                heapq.heappush(self._heap, (neg_score, version, snapshot))
                break
            
            # Restore skipped (non-matching but still valid) entries
            for item in skipped:
                heapq.heappush(self._heap, item)
            
            return best

    async def remove_worker(self, worker_id: int):
        """Remove a worker. Heap entries become stale and are lazily discarded."""
        async with self._lock:
            wid = str(worker_id)
            self._current_versions.pop(wid, None)
            # Lazy deletion: stale entries are discarded on peek/pop
            # Optionally compact if heap grows too large
            if len(self._heap) > 1000:
                self._heap = [
                    item for item in self._heap
                    if str(item[2].worker_id) in self._current_versions
                    and item[1] == self._current_versions[str(item[2].worker_id)]
                ]
                heapq.heapify(self._heap)

    async def rebuild(self, workers: Dict[str, Tuple[float, WorkerSnapshot, int]]):
        """Rebuild the entire queue from a dict of {worker_id: (score, snapshot, version)}."""
        async with self._lock:
            self._current_versions = {wid: version for wid, (_, _, version) in workers.items()}
            self._heap = [(-score, version, snapshot) for score, snapshot, version in workers.values()]
            heapq.heapify(self._heap)