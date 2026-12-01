from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import app

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_redirect_and_stats():
    create_resp = client.post(
        "/api/links",
        json={"original_url": "https://example.com", "custom_code": "pytest1"},
    )
    assert create_resp.status_code == 201
    assert create_resp.json()["code"] == "pytest1"

    redirect_resp = client.get("/pytest1", follow_redirects=False)
    assert redirect_resp.status_code == 307
    assert redirect_resp.headers["location"] == "https://example.com"

    stats_resp = client.get("/api/links/pytest1/stats")
    assert stats_resp.status_code == 200
    assert stats_resp.json()["total_clicks"] == 1