"""
Shared pytest fixtures.

Settings are populated from environment variables before the app is imported so
the suite does not depend on a developer's local ".env". ENVIRONMENT is forced
to "production" because the app only attaches its file log handler outside
production; this keeps test runs from appending to the tracked app.log.
"""

import os

import frontmatter
import pytest

os.environ["ENVIRONMENT"] = "production"
os.environ.setdefault("MAIL_SERVER", "localhost")
os.environ.setdefault("MAIL_PORT", "25")
os.environ.setdefault("MAIL_USERNAME", "test@example.com")
os.environ.setdefault("MAIL_FROM", "SCOM Test")
os.environ.setdefault("MAIL_USE_TLS", "false")
os.environ.setdefault("OFFICIAL_HOME_MAIL", "admin@example.com")

from fastapi.testclient import TestClient  # noqa: E402

from src.main import app  # noqa: E402


@pytest.fixture
def client():
    """An HTTP client bound to the real FastAPI app."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def blog_dir(tmp_path, monkeypatch):
    """Point the blog loader at an empty temporary content directory."""
    content_dir = tmp_path / "content"
    content_dir.mkdir()
    monkeypatch.setattr("src.utils.blogs.CONTENT_DIR", str(content_dir))
    return content_dir


@pytest.fixture
def write_post(blog_dir):
    """
    Factory that writes a markdown post with frontmatter into the temporary
    content directory. Only the metadata a test cares about needs to be passed.
    """

    def _write(filename: str, content: str = "# Heading\n\nBody text.", **metadata):
        post = frontmatter.Post(content, **metadata)
        (blog_dir / filename).write_text(frontmatter.dumps(post), encoding="utf-8")

    return _write
