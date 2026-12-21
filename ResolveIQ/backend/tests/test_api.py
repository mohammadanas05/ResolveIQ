import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from database import Base, get_db


# Separate in-memory SQLite database for testing
TEST_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine,
)


# Test database fixture
@pytest.fixture
def client():
    Base.metadata.create_all(bind=test_engine)

    # Clear test database before each test
    db = TestingSessionLocal()

    for table in reversed(Base.metadata.sorted_tables):
        db.execute(table.delete())

    db.commit()
    db.close()

    # Override the application's database dependency
    def override_get_db():
        test_db = TestingSessionLocal()
        try:
            yield test_db
        finally:
            test_db.close()

    app.dependency_overrides[get_db] = override_get_db

    test_client = TestClient(app)

    yield test_client

    app.dependency_overrides.clear()


# 1. Test home endpoint
def test_home(client):
    response = client.get("/")

    assert response.status_code == 200


# 2. Test health endpoint
def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200


# 3. Test incident creation
def test_create_incident(client):
    response = client.post(
        "/incidents",
        json={
            "title": "Test Database Failure",
            "description": "Testing database failure handling.",
            "service": "test-service",
            "severity": "HIGH",
        },
    )

    assert response.status_code == 201
    assert response.json()["service"] == "test-service"
    assert response.json()["severity"] == "HIGH"


# 4. Test incident listing
def test_list_incidents(client):
    client.post(
        "/incidents",
        json={
            "title": "Test Incident",
            "description": "Testing incident listing.",
            "service": "test-service",
            "severity": "MEDIUM",
        },
    )

    response = client.get("/incidents")

    assert response.status_code == 200
    assert len(response.json()) == 1


# 5. Test log creation and listing
def test_create_and_list_logs(client):
    create_response = client.post(
        "/logs",
        json={
            "service": "test-service",
            "level": "ERROR",
            "message": "Test database query failed.",
        },
    )

    assert create_response.status_code == 201

    list_response = client.get("/logs")

    assert list_response.status_code == 200
    assert len(list_response.json()) == 1


# 6. Test automatic incident detection
def test_automatic_incident_detection(client):
    last_response = None

    for number in range(5):
        last_response = client.post(
            "/logs",
            json={
                "service": "inventory-test",
                "level": "ERROR",
                "message": f"Database query failed, test error {number}.",
            },
        )

        assert last_response.status_code == 201

    result = last_response.json()

    assert result["detected_incident"] is not None
    assert result["detected_incident"]["service"] == "inventory-test"
    assert result["detected_incident"]["severity"] == "HIGH"
    assert result["detected_incident"]["detection_type"] == "AUTOMATIC"


# 7. Test incident status update
def test_incident_status_update(client):
    create_response = client.post(
        "/incidents",
        json={
            "title": "Status Update Test",
            "description": "Testing incident status updates.",
            "service": "status-test",
            "severity": "HIGH",
        },
    )

    assert create_response.status_code == 201

    incident_id = create_response.json()["id"]

    update_response = client.patch(
        f"/incidents/{incident_id}/status",
        json={
            "status": "INVESTIGATING"
        },
    )

    assert update_response.status_code == 200
    assert update_response.json()["status"] == "INVESTIGATING"


# 8. Test root cause analysis
def test_root_cause_analysis(client):
    last_response = None

    for number in range(5):
        last_response = client.post(
            "/logs",
            json={
                "service": "database-test",
                "level": "ERROR",
                "message": f"Database query failed, test error {number}.",
            },
        )

        assert last_response.status_code == 201

    detected_incident = last_response.json()["detected_incident"]

    assert detected_incident is not None

    incident_id = detected_incident["id"]

    response = client.get(
        f"/incidents/{incident_id}/analysis"
    )

    assert response.status_code == 200
    assert response.json()["analysis_type"] == "RULE_BASED"
    assert response.json()["confidence"] == "HIGH"

    print("\nRCA RESPONSE:", response.json())