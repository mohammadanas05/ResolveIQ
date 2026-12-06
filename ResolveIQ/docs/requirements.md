# ResolveIQ — Software Requirements

## 1. Objective
Build a platform that helps engineering teams monitor registered applications, inspect structured logs, identify configurable error patterns, and manage incidents.

## 2. Intended users
- **Administrator:** manages workspace members, services, and configuration.
- **Engineer:** views logs, investigates incidents, and records resolutions.

## 3. Functional requirements
- FR-01: Users can register and authenticate.
- FR-02: Authorized users can register and manage services.
- FR-03: Services can submit structured application logs.
- FR-04: Users can search and filter logs by service, severity, time, and correlation identifier.
- FR-05: The system can evaluate configurable incident-detection rules.
- FR-06: The system can create, assign, update, and close incidents.
- FR-07: The system can present relevant log evidence for an incident.
- FR-08: An AI-assisted workflow can summarize evidence and suggest possible causes.
- FR-09: The system can retrieve relevant troubleshooting documents and cite their sources.
- FR-10: Users can record investigation notes and final resolutions.

## 4. Non-functional requirements
- Validate and sanitize external input.
- Enforce authorization on protected resources.
- Store secrets outside source control.
- Use structured logging and meaningful error responses.
- Keep services modular and testable.
- Provide automated unit and integration tests.
- Avoid presenting AI-generated hypotheses as confirmed facts.

## 5. MVP scope
The first MVP will prioritize service registration, log ingestion, log search, rule-based incident creation, and incident lifecycle management. AI investigation and document retrieval will follow after the core workflow is tested.

## 6. Acceptance criteria for the first MVP
- A user can register a service.
- A service can submit a valid structured log.
- An authorized user can retrieve and filter logs.
- A configured rule can create an incident from matching logs.
- An engineer can assign, update, and close an incident.
- Automated tests cover the principal success and failure paths.
