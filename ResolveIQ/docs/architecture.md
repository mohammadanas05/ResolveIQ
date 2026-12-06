# ResolveIQ — Initial Architecture

## High-level components

1. **Web client (Next.js):** dashboard, service management, log explorer, incident queue, and incident detail views.
2. **API (FastAPI):** authentication, authorization, validation, service registry, log ingestion, search, and incident lifecycle endpoints.
3. **PostgreSQL:** users, teams, services, incidents, rules, and log metadata.
4. **Redis:** short-lived cache and task broker.
5. **Worker (Celery):** asynchronous rule evaluation, enrichment, and later document processing.
6. **Qdrant:** vector index for troubleshooting knowledge (later milestone).
7. **AI provider adapter:** model integration behind a replaceable interface (later milestone).
8. **Simulator:** generates deterministic sample services, logs, and failure scenarios.

## Initial event flow
1. A simulated service sends a structured log to the API.
2. The API validates the payload and persists the event.
3. A background task evaluates enabled detection rules.
4. A matching rule creates or updates an incident.
5. The dashboard displays the incident and its supporting events.
6. In a later milestone, the investigation service retrieves relevant evidence and documentation before asking an LLM to produce a cited hypothesis.

## Design constraints
- The first version is a modular monolith, not a premature microservices deployment.
- PostgreSQL is the source of truth for transactional records.
- Redis is not the durable source of truth.
- AI recommendations must include supporting evidence and uncertainty.
- Never execute commands or remediation actions suggested by an LLM automatically.

## Future scaling considerations
Partition or archive high-volume log data, add ingestion batching, separate workers by task type, and introduce dedicated observability/metrics as measured load justifies them.
