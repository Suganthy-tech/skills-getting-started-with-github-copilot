from src.app import activities


ACTIVITY = "Chess Club"
EMAIL = "test@example.com"


def test_root_redirects_to_static_page(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities(client):
    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == activities


def test_signup_registers_participant(client):
    response = client.post(
        f"/activities/{ACTIVITY}/signup",
        params={"email": EMAIL},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": f"Signed up {EMAIL} for {ACTIVITY}"
    }
    assert EMAIL in activities[ACTIVITY]["participants"]


def test_signup_rejects_duplicate_participant(client):
    client.post(f"/activities/{ACTIVITY}/signup", params={"email": EMAIL})

    response = client.post(
        f"/activities/{ACTIVITY}/signup",
        params={"email": EMAIL},
    )

    assert response.status_code == 400
    assert response.json() == {
        "detail": "Student already signed up for this activity"
    }
    assert activities[ACTIVITY]["participants"].count(EMAIL) == 1


def test_signup_rejects_unknown_activity(client):
    response = client.post(
        "/activities/Unknown/signup",
        params={"email": EMAIL},
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}


def test_unregister_removes_participant(client):
    client.post(f"/activities/{ACTIVITY}/signup", params={"email": EMAIL})

    response = client.delete(
        f"/activities/{ACTIVITY}/signup",
        params={"email": EMAIL},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {EMAIL} from {ACTIVITY}"
    }
    assert EMAIL not in activities[ACTIVITY]["participants"]


def test_unregister_rejects_participant_who_is_not_signed_up(client):
    response = client.delete(
        f"/activities/{ACTIVITY}/signup",
        params={"email": EMAIL},
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Student is not signed up for this activity"
    }


def test_unregister_rejects_unknown_activity(client):
    response = client.delete(
        "/activities/Unknown/signup",
        params={"email": EMAIL},
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}
