# MountainAI Worker Architecture

```mermaid
graph TD
    Manager[WorkerManager] --> Scheduler[WorkflowScheduler]
    Scheduler --> Dispatcher[Dispatcher]
    Dispatcher --> WorkerPool[WorkerPool]
    WorkerPool --> Worker[WorkerCoordinator]
    Worker --> Executor[ExecutorRegistry/Executor]
    
    subgraph "Orchestration Layer"
        Manager
        Scheduler
    end
    
    subgraph "Execution Layer"
        Dispatcher
        WorkerPool
        Worker
        Executor
    end
```

## Component Responsibilities

1.  **WorkerManager**: Entry point, lifecycle management (start/stop), global configuration.
2.  **WorkflowScheduler**: Orchestration logic, dependency resolution, pipeline state management.
3.  **Dispatcher**: Routing logic, selects best worker via `SchedulingPolicy`, triggers execution.
4.  **WorkerPool**: Manages collection of `WorkerCoordinator` instances, resource monitoring.
5.  **WorkerCoordinator**: Thin orchestrator, delegates to `WorkerServices` (Execution, Heartbeat, Lease, Progress).
6.  **Executor**: Concrete implementation of task logic (AI, Video, etc.), registered via `ExecutorRegistry`.