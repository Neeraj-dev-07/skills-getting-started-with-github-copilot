"""Backend tests for Mergington High School Activity API."""

import copy

from fastapi.testclient import TestClient
from src import app


@pytest.fixture(autouse=True)
def reset_activities():
    """Reset the activity data after each test so tests remain isolated."""
    original_activities = copy.deepcopy(app.activities)
    yield
    app.activities.clear()
    app.activities.update(copy.deepcopy(original_activities))


@pytest.fixture
def client():
    return TestClient(app.app)


def test_root_redirects_to_static_index(client):
    response = client.get("/")
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_all_activities(client):
    response = client.get("/activities")
    assert response.status_code == 200
    payload = response.json()
    assert isinstance(payload, dict)
    assert len(payload) == 9
    assert "Chess Club" in payload
    assert payload["Chess Club"]["description"] == "Learn strategies and compete in chess tournaments"
    assert payload["Chess Club"]["participants"] == [
        "michael@mergington.edu",
        "daniel@mergington.edu",
    ]


def test_signup_for_activity_adds_new_participant(client):
    new_email = "newstudent@mergington.edu"
    response = client.post("/activities/Chess%20Club/signup", params={"email": new_email})

    assert response.status_code == 200
    assert response.json()["message"] == f"Signed up {new_email} for Chess Club"
    assert new_email in app.activities["Chess Club"]["participants"]


def test_signup_duplicate_participant_returns_400(client):
    existing_email = "michael@mergington.edu"
    response = client.post("/activities/Chess%20Club/signup", params={"email": existing_email})

    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"


def test_signup_for_nonexistent_activity_returns_404(client):
    response = client.post("/activities/Unknown%20Club/signup", params={"email": "student@mergington.edu"})

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_remove_participant_from_activity(client):
    participant_email = "michael@mergington.edu"
    response = client.delete(f"/activities/Chess%20Club/participants/{participant_email}")

    assert response.status_code == 200
    assert response.json()["message"] == f"Removed {participant_email} from Chess Club"
    assert participant_email not in app.activities["Chess Club"]["participants"]


def test_remove_unknown_participant_returns_404(client):
    response = client.delete("/activities/Chess%20Club/participants/unknown@mergington.edu")

    assert response.status_code == 404
    assert response.json()["detail"] == "Participant not found in this activity"


def test_remove_participant_from_nonexistent_activity_returns_404(client):
    response = client.delete("/activities/Unknown%20Club/participants/student@mergington.edu")

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
