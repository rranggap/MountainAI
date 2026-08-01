# MountainAI Infrastructure Roadmap

## Phase 1: Current State (SQLite)
- [x] Task Queue & Persistence
- [x] Priority Scheduling
- [x] Worker Health & Capability Management
- [x] DAG & Pipeline Orchestration
- [x] Event-Driven Architecture

## Phase 2: Scalability & Performance (PostgreSQL)
- [ ] Migrate `QueueRepository`, `LeaseRepository`, `StatsRepository`, `PipelineRepository` to PostgreSQL.
- [ ] Implement connection pooling for high-concurrency access.
- [ ] Utilize PostgreSQL `LISTEN/NOTIFY` for real-time event propagation, replacing polling.
- [ ] Leverage JSONB for flexible task metadata storage.

## Phase 3: High-Throughput Messaging (Redis & NATS)
- [ ] Integrate Redis for transient state, caching, and high-speed task locking.
- [ ] Implement NATS JetStream as the primary message backbone for inter-worker communication.
- [ ] Decouple task dispatching from database state using NATS subjects.
- [ ] Enable horizontal scaling of workers across multiple nodes.

## Phase 4: Distributed Resilience
- [ ] Implement distributed tracing (OpenTelemetry).
- [ ] Deploy multi-region worker clusters.
- [ ] Automate failover and load balancing across NATS clusters.