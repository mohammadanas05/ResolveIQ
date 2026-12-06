# ResolveIQ — Initial API Design

API prefix: `/api/v1`

| Method | Endpoint | Purpose | Planned access |
|---|---|---|---|
| POST | `/auth/register` | Create account | Public |
| POST | `/auth/login` | Authenticate | Public |
| GET | `/services` | List workspace services | Authenticated |
| POST | `/services` | Register a service | Admin/authorized |
| GET | `/services/{service_id}` | View service | Authenticated |
| POST | `/logs/ingest` | Submit structured logs | Service credential |
| GET | `/logs` | Search/filter logs | Authenticated |
| GET | `/incidents` | List incidents | Authenticated |
| GET | `/incidents/{incident_id}` | Incident details | Authenticated |
| PATCH | `/incidents/{incident_id}` | Update status/assignee | Authorized |
| POST | `/incidents/{incident_id}/notes` | Add investigation note | Authorized |

## API conventions
- Use JSON request and response bodies.
- Validate request schemas.
- Return appropriate HTTP status codes.
- Use pagination for list endpoints.
- Apply workspace-level authorization.
- Do not expose secrets in responses or logs.

These are proposed endpoints; request/response schemas will be finalized during implementation.
