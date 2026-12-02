"""Unit tests for the Pydantic form schemas."""

import pytest
from pydantic import ValidationError

from src.schemas.forms import ContactForm, GetInvolvedForm


def valid_contact_payload(**overrides):
    payload = {
        "username": "Jane Doe",
        "from_email": "jane@example.com",
        "phone_number": "+254700000000",
        "message": "I would like to help.",
    }
    payload.update(overrides)
    return payload


def test_contact_form_accepts_valid_payload():
    form = ContactForm(**valid_contact_payload())

    assert form.username == "Jane Doe"
    assert str(form.from_email) == "jane@example.com"


def test_contact_form_allows_empty_phone_number():
    form = ContactForm(**valid_contact_payload(phone_number=""))

    assert form.phone_number == ""


def test_contact_form_rejects_invalid_email():
    with pytest.raises(ValidationError):
        ContactForm(**valid_contact_payload(from_email="not-an-email"))


def test_contact_form_rejects_extra_fields():
    with pytest.raises(ValidationError):
        ContactForm(**valid_contact_payload(admin=True))


def test_get_involved_form_requires_interest():
    with pytest.raises(ValidationError):
        GetInvolvedForm(**valid_contact_payload())


def test_get_involved_form_accepts_interest():
    form = GetInvolvedForm(**valid_contact_payload(interest="volunteering"))

    assert form.interest == "volunteering"
