"""Integration tests for the server-rendered page routes."""

from datetime import date

import pytest


def post_metadata(**overrides):
    metadata = {
        "id": "1",
        "title": "A Post",
        "slug": "a-post",
        "author": "Admin",
        "cover": "/static/images/blogs/cover.png",
        "draft": False,
        "date_posted": date(2024, 1, 1),
        "last_modified": date(2024, 1, 1),
        "tags": "stories",
    }
    metadata.update(overrides)
    return metadata


@pytest.mark.parametrize(
    "path",
    [
        "/",
        "/about-us",
        "/programs",
        "/get-involved",
        "/contact-us",
        "/donate",
        "/blog-list",
        "/privacy-policy",
    ],
)
def test_public_pages_render(client, path):
    response = client.get(path)

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")


def test_home_renders_hero_carousel(client):
    response = client.get("/")

    assert 'id="heroCarousel"' in response.text
    assert "hero-indicator" in response.text
    assert "carousel-item" in response.text


def test_home_renders_mission_and_faq_sections(client):
    response = client.get("/")

    assert "Our Mission" in response.text
    assert "FAQ" in response.text


def test_blog_list_filters_by_category(client, write_post):
    write_post(
        "story.md",
        **post_metadata(title="Story Post", slug="story-post", tags="stories"),
    )
    write_post(
        "event.md",
        **post_metadata(
            title="Event Post", slug="event-post", tags="events", id="2"
        ),
    )

    response = client.get("/blog-list?category=stories")

    assert response.status_code == 200
    assert "Story Post" in response.text
    assert "Event Post" not in response.text


def test_blog_list_without_posts_shows_empty_state(client, blog_dir):
    response = client.get("/blog-list")

    assert response.status_code == 200
    assert "No stories here yet" in response.text


def test_blog_list_rejects_unknown_category(client):
    response = client.get("/blog-list?category=not-a-category")

    assert response.status_code == 422
    assert response.headers["content-type"].startswith("text/html")


def test_blog_post_renders_matching_slug(client, write_post):
    write_post(
        "post.md",
        **post_metadata(
            title="A Test Story",
            slug="test-story",
            content="# Heading\n\nThis is the body of the story.",
        ),
    )

    response = client.get("/blog-post/test-story")

    assert response.status_code == 200
    assert "A Test Story" in response.text
    assert "This is the body of the story." in response.text


def test_blog_post_returns_404_page_for_unknown_slug(client):
    response = client.get("/blog-post/does-not-exist")

    assert response.status_code == 404
    assert response.headers["content-type"].startswith("text/html")
    assert "404" in response.text


def test_unknown_page_returns_custom_404_page(client):
    response = client.get("/this-page-does-not-exist")

    assert response.status_code == 404
    assert response.headers["content-type"].startswith("text/html")
    assert "404" in response.text
