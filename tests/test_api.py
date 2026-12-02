"""Integration tests for the JSON form endpoints under /api."""

import pytest

from src.utils.emails import send_contact_us_email, send_get_involved_email


@pytest.fixture
def queued_emails(monkeypatch):
    """Replace the background email task and record what would have been sent."""
    calls = []

    async def fake_send_in_background(send_fn, **kwargs):
        calls.append((send_fn, kwargs))

    monkeypatch.setattr("src.api.send_in_background", fake_send_in_background)
    return calls


def contact_payload(**overrides):
    payload = {
        "username": "Jane Doe",
        "from_email": "jane@example.com",
        "phone_number": "+254700000000",
        "message": "I would like to help.",
    }
    payload.update(overrides)
    return payload


def test_contact_form_returns_success_json(client, queued_emails):
    response = client.post("/api/contact-us", data=contact_payload())

    assert response.status_code == 200
    assert response.json() == {
        "status": "success",
        "detail": "Message sent successfully!",
    }


def test_contact_form_queues_background_email(client, queued_emails):
    client.post("/api/contact-us", data=contact_payload())

    assert len(queued_emails) == 1
    send_fn, kwargs = queued_emails[0]
    assert send_fn is send_contact_us_email
    assert kwargs["reply_to"] == "jane@example.com"
    assert kwargs["username"] == "Jane Doe"
    assert kwargs["message"] == "I would like to help."


def test_contact_form_treats_empty_phone_number_as_none(client, queued_emails):
    client.post("/api/contact-us", data=contact_payload(phone_number=""))

    _, kwargs = queued_emails[0]
    assert kwargs["phone_number"] is None


def test_contact_form_rejects_missing_fields(client):
    response = client.post(
        "/api/contact-us",
        data={"from_email": "jane@example.com", "phone_number": "", "message": "Hi"},
    )

    assert response.status_code == 422
    assert response.headers["content-type"].startswith("application/json")
    assert response.json()["detail"][0]["loc"][-1] == "username"


def test_contact_form_rejects_invalid_email(client):
    response = client.post(
        "/api/contact-us", data=contact_payload(from_email="not-an-email")
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][-1] == "from_email"


def test_contact_form_rejects_extra_fields(client):
    response = client.post("/api/contact-us", data=contact_payload(admin="true"))

    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == "extra_forbidden"


def test_get_involved_form_returns_success_json(client, queued_emails):
    response = client.post(
        "/api/get-involved", data=contact_payload(interest="volunteering")
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_get_involved_form_queues_background_email(client, queued_emails):
    client.post("/api/get-involved", data=contact_payload(interest="volunteering"))

    send_fn, kwargs = queued_emails[0]
    assert send_fn is send_get_involved_email
    assert kwargs["interest"] == "volunteering"


def test_get_involved_form_requires_interest(client):
    response = client.post("/api/get-involved", data=contact_payload())

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][-1] == "interest"


def test_unknown_api_route_returns_json_404(client):
    response = client.get("/api/does-not-exist")

    assert response.status_code == 404
    assert response.headers["content-type"].startswith("application/json")
    assert response.json() == {"detail": "Not Found"}
