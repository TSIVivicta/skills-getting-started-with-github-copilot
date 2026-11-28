import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


ACTIVITY_NAME = "Test Activity"


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sample_activity(monkeypatch):
    activity = {
        "description": "A test activity",
        "schedule": "Mondays",
        "max_participants": 5,
        "participants": [],
    }
    monkeypatch.setitem(activities, ACTIVITY_NAME, activity)
    return activity


def test_get_activities_returns_activity_details(client, sample_activity):
    # Arrange
    expected_participants = sample_activity["participants"]

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json()[ACTIVITY_NAME]["participants"] == expected_participants
    assert response.json()[ACTIVITY_NAME]["max_participants"] == 5


def test_signup_adds_participant(client, sample_activity):
    # Arrange
    email = "student@example.edu"

    # Act
    response = client.post(
        f"/activities/{ACTIVITY_NAME}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for {ACTIVITY_NAME}"}
    assert sample_activity["participants"] == [email]


def test_signup_rejects_duplicate_participant(client, sample_activity):
    # Arrange
    email = "student@example.edu"
    sample_activity["participants"].append(email)

    # Act
    response = client.post(
        f"/activities/{ACTIVITY_NAME}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert sample_activity["participants"] == [email]


def test_signup_returns_not_found_for_unknown_activity(client):
    # Arrange
    email = "student@example.edu"

    # Act
    response = client.post(
        "/activities/Unknown%20Activity/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_removes_all_matching_participant_entries(
    client, sample_activity
):
    # Arrange
    email = "student@example.edu"
    sample_activity["participants"] = [
        email,
        "another@example.edu",
        email,
    ]

    # Act
    response = client.delete(
        f"/activities/{ACTIVITY_NAME}/participants",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {email} from {ACTIVITY_NAME}"
    }
    assert sample_activity["participants"] == ["another@example.edu"]


def test_unregister_returns_not_found_for_unregistered_participant(
    client, sample_activity
):
    # Arrange
    email = "student@example.edu"

    # Act
    response = client.delete(
        f"/activities/{ACTIVITY_NAME}/participants",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == (
        "Student is not signed up for this activity"
    )
    assert sample_activity["participants"] == []


def test_unregister_returns_not_found_for_unknown_activity(client):
    # Arrange
    email = "student@example.edu"

    # Act
    response = client.delete(
        "/activities/Unknown%20Activity/participants",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
