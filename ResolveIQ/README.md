# ResolveIQ

**AI-Powered Production Incident Detection, Root Cause Analysis and Resolution Platform**

ResolveIQ is a learning and portfolio project that helps software engineering teams collect application logs, detect configurable error patterns, investigate incidents, and manage resolutions.

## Project status
Day 1 — planning and repository scaffold.

## Planned capabilities
- User authentication and team roles
- Application/service registration
- Structured log ingestion and search
- Rule-based incident detection
- Incident assignment and lifecycle tracking
- AI-assisted investigation grounded in log evidence
- Retrieval of troubleshooting documentation
- Testing, containerization and deployment

## Planned technology
- Frontend: Next.js, TypeScript, Tailwind CSS
- Backend: Python, FastAPI
- Database: PostgreSQL
- Cache/queue: Redis
- Background tasks: Celery
- Vector search: Qdrant
- AI integration: Gemini API (provider abstraction planned)
- Testing: Pytest
- DevOps: Docker, GitHub Actions

## Repository layout
```text
ResolveIQ/
├── backend/
├── frontend/
├── simulator/
├── docs/
├── .gitignore
└── README.md
```

## Development principles
1. Build a working, testable core before adding AI.
2. Never commit credentials, tokens, personal data, or production logs.
3. Treat AI output as an investigative aid, not an authoritative diagnosis.
4. Measure retrieval and detection quality using documented test cases.
5. Keep changes small and commit them with meaningful messages.

## Local setup
See [docs/day-1-setup.md](docs/day-1-setup.md).

## Documentation
- [Requirements](docs/requirements.md)
- [Architecture](docs/architecture.md)
- [API design](docs/api-design.md)
- [Day 1 setup](docs/day-1-setup.md)

## Author
Mohammad Anas  
B.Tech, Computer Science and Business Systems  
B V Raju Institute of Technology
