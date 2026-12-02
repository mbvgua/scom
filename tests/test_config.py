"""Unit tests for application settings."""

from src.config import Settings


def base_settings(**overrides):
    values = {
        "mail_server": "localhost",
        "mail_port": 25,
        "mail_username": "test@example.com",
        "mail_from": "SCOM Test",
        "mail_use_tls": False,
        "official_home_mail": "admin@example.com",
    }
    values.update(overrides)
    return Settings(**values)


def test_is_production_is_true_for_production_environment():
    assert base_settings(environment="production").is_production is True


def test_is_production_is_case_insensitive():
    assert base_settings(environment="PRODUCTION").is_production is True


def test_is_production_is_false_for_other_environments():
    assert base_settings(environment="development").is_production is False
