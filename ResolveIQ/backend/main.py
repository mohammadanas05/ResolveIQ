from datetime import datetime, timezone, timedelta
from enum import Enum
from uuid import UUID, uuid4

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import IncidentDB, LogDB


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

app = FastAPI(
    title="ResolveIQ API",
    description="Production Incident Management Platform",
    version="0.5.0"
)


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)


# --------------------------------------------------
# ENUMS
# --------------------------------------------------

class Severity(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class Status(str, Enum):
    OPEN = "OPEN"
    INVESTIGATING = "INVESTIGATING"
    RESOLVED = "RESOLVED"


class LogLevel(str, Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


# --------------------------------------------------
# PYDANTIC MODELS
# --------------------------------------------------

class IncidentCreate(BaseModel):
    title: str = Field(min_length=5, max_length=150)
    description: str = Field(min_length=10)
    service: str = Field(min_length=2, max_length=100)
    severity: Severity


class IncidentStatusUpdate(BaseModel):
    status: Status


class LogCreate(BaseModel):
    service: str = Field(min_length=2, max_length=100)
    level: LogLevel
    message: str = Field(min_length=3, max_length=2000)


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

ERROR_THRESHOLD = 5
DETECTION_WINDOW_MINUTES = 5
RCA_WINDOW_MINUTES = 30


# --------------------------------------------------
# RESPONSE HELPERS
# --------------------------------------------------

def incident_response(incident):
    return {
        "id": incident.id,
        "title": incident.title,
        "description": incident.description,
        "service": incident.service,
        "severity": incident.severity,
        "status": incident.status,
        "detection_type": incident.detection_type,
        "created_at": incident.created_at
    }


def log_response(log):
    return {
        "id": log.id,
        "service": log.service,
        "level": log.level,
        "message": log.message,
        "timestamp": log.created_at
    }


# --------------------------------------------------
# HOME AND HEALTH ENDPOINTS
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Welcome to ResolveIQ!",
        "status": "running",
        "version": "0.5.0"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "project": "ResolveIQ"
    }


# --------------------------------------------------
# INCIDENT MANAGEMENT
# --------------------------------------------------

@app.post("/incidents", status_code=201)
def create_incident(
    data: IncidentCreate,
    db: Session = Depends(get_db)
):
    incident = IncidentDB(
        id=str(uuid4()),
        title=data.title,
        description=data.description,
        service=data.service,
        severity=data.severity.value,
        status=Status.OPEN.value,
        detection_type="MANUAL"
    )

    db.add(incident)
    db.commit()
    db.refresh(incident)

    return incident_response(incident)


@app.get("/incidents")
def get_incidents(db: Session = Depends(get_db)):
    incidents = (
        db.query(IncidentDB)
        .order_by(IncidentDB.created_at.desc())
        .all()
    )

    return [incident_response(item) for item in incidents]


@app.get("/incidents/{incident_id}")
def get_incident(
    incident_id: UUID,
    db: Session = Depends(get_db)
):
    incident = db.query(IncidentDB).filter(
        IncidentDB.id == str(incident_id)
    ).first()

    if incident is None:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    return incident_response(incident)


@app.patch("/incidents/{incident_id}/status")
def update_incident_status(
    incident_id: UUID,
    data: IncidentStatusUpdate,
    db: Session = Depends(get_db)
):
    incident = db.query(IncidentDB).filter(
        IncidentDB.id == str(incident_id)
    ).first()

    if incident is None:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    incident.status = data.status.value

    db.commit()
    db.refresh(incident)

    return incident_response(incident)


# --------------------------------------------------
# AUTOMATIC INCIDENT DETECTION ENGINE
# --------------------------------------------------

def detect_incidents(service: str, db: Session):

    cutoff = datetime.now(timezone.utc) - timedelta(
        minutes=DETECTION_WINDOW_MINUTES
    )

    recent_errors = (
        db.query(LogDB)
        .filter(
            LogDB.service == service,
            LogDB.level.in_([
                LogLevel.ERROR.value,
                LogLevel.CRITICAL.value
            ]),
            LogDB.created_at >= cutoff
        )
        .all()
    )

    if len(recent_errors) < ERROR_THRESHOLD:
        return None

    existing_incident = (
        db.query(IncidentDB)
        .filter(
            IncidentDB.service == service,
            IncidentDB.status != Status.RESOLVED.value,
            IncidentDB.detection_type == "AUTOMATIC"
        )
        .first()
    )

    if existing_incident:
        return None

    incident = IncidentDB(
        id=str(uuid4()),
        title=f"Repeated errors detected in {service}",
        description=(
            f"{len(recent_errors)} error logs detected "
            f"within {DETECTION_WINDOW_MINUTES} minutes."
        ),
        service=service,
        severity=Severity.HIGH.value,
        status=Status.OPEN.value,
        detection_type="AUTOMATIC"
    )

    db.add(incident)
    db.commit()
    db.refresh(incident)

    return incident_response(incident)


# --------------------------------------------------
# LOG INGESTION
# --------------------------------------------------

@app.post("/logs", status_code=201)
def create_log(
    data: LogCreate,
    db: Session = Depends(get_db)
):
    log_entry = LogDB(
        id=str(uuid4()),
        service=data.service,
        level=data.level.value,
        message=data.message
    )

    db.add(log_entry)
    db.commit()
    db.refresh(log_entry)

    detected_incident = detect_incidents(data.service, db)

    return {
        "log": log_response(log_entry),
        "detected_incident": detected_incident
    }


@app.get("/logs")
def get_logs(db: Session = Depends(get_db)):

    logs = (
        db.query(LogDB)
        .order_by(LogDB.created_at.desc())
        .all()
    )

    return [log_response(log) for log in logs]


# --------------------------------------------------
# ROOT CAUSE ANALYSIS ENGINE
# --------------------------------------------------

def analyze_root_cause(incident, db: Session):

    cutoff = datetime.now(timezone.utc) - timedelta(
        minutes=RCA_WINDOW_MINUTES
    )

    service_logs = (
        db.query(LogDB)
        .filter(
            LogDB.service == incident.service,
            LogDB.level.in_([
                LogLevel.ERROR.value,
                LogLevel.CRITICAL.value
            ]),
            LogDB.created_at >= cutoff
        )
        .order_by(LogDB.created_at.asc())
        .all()
    )

    rules = [
        {
            "keywords": ["database", "sql", "query"],
            "cause": "Possible database failure or database query issue.",
            "actions": [
                "Check database server availability.",
                "Inspect database error logs.",
                "Verify database query performance."
            ]
        },
        {
            "keywords": ["timeout", "timed out"],
            "cause": "Possible request timeout or slow dependency.",
            "actions": [
                "Check service response times.",
                "Inspect slow network or dependency requests.",
                "Review timeout configuration."
            ]
        },
        {
            "keywords": [
                "connection refused",
                "connection reset"
            ],
            "cause": "Possible connection failure between services.",
            "actions": [
                "Verify the dependent service is running.",
                "Check network connectivity.",
                "Inspect service connection settings."
            ]
        },
        {
            "keywords": [
                "authentication",
                "unauthorized",
                "invalid token"
            ],
            "cause": "Possible authentication or authorization failure.",
            "actions": [
                "Verify credentials and access tokens.",
                "Check authentication service logs.",
                "Review permission configuration."
            ]
        },
        {
            "keywords": ["memory", "out of memory", "heap"],
            "cause": "Possible memory exhaustion.",
            "actions": [
                "Inspect application memory usage.",
                "Check for memory leaks.",
                "Review memory allocation limits."
            ]
        },
        {
            "keywords": ["disk full", "no space left"],
            "cause": "Possible storage capacity issue.",
            "actions": [
                "Check available disk space.",
                "Inspect application log storage.",
                "Review disk cleanup policies."
            ]
        }
    ]

    matched_rule = None
    evidence_logs = []

    for rule in rules:
        matches = [
            log for log in service_logs
            if any(
                keyword in log.message.lower()
                for keyword in rule["keywords"]
            )
        ]

        if matches:
            matched_rule = rule
            evidence_logs = matches
            break

    if matched_rule:

        if len(evidence_logs) >= 3:
            confidence = "HIGH"
        elif len(evidence_logs) >= 2:
            confidence = "MEDIUM"
        else:
            confidence = "LOW"

        root_cause = matched_rule["cause"]
        recommendations = matched_rule["actions"]

    else:
        confidence = "LOW"

        root_cause = (
            "No known failure pattern identified "
            "from recent application logs."
        )

        recommendations = [
            "Inspect application logs manually.",
            "Check dependent services.",
            "Collect more diagnostic information."
        ]

        evidence_logs = service_logs[-5:]

    return {
        "incident_id": incident.id,
        "service": incident.service,
        "analysis_type": "RULE_BASED",
        "root_cause_hypothesis": root_cause,
        "confidence": confidence,
        "evidence": [
            {
                "level": log.level,
                "message": log.message,
                "timestamp": log.created_at.isoformat()
            }
            for log in evidence_logs[-10:]
        ],
        "recommended_actions": recommendations,
        "note": (
            "This is an automated hypothesis, "
            "not a confirmed root cause."
        )
    }


# --------------------------------------------------
# INCIDENT RCA API ENDPOINT
# --------------------------------------------------

@app.get("/incidents/{incident_id}/analysis")
def get_incident_analysis(
    incident_id: UUID,
    db: Session = Depends(get_db)
):
    incident = db.query(IncidentDB).filter(
        IncidentDB.id == str(incident_id)
    ).first()

    if incident is None:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    return analyze_root_cause(incident, db)