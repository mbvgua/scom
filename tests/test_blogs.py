"""Unit tests for the markdown-backed blog loader."""

from datetime import date

from src.utils.blogs import get_all_blogs, get_blog_by_slug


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


def test_get_all_blogs_returns_empty_list_when_directory_is_missing(
    tmp_path, monkeypatch
):
    monkeypatch.setattr("src.utils.blogs.CONTENT_DIR", str(tmp_path / "missing"))

    assert get_all_blogs() == []


def test_get_all_blogs_ignores_non_markdown_files(write_post, blog_dir):
    write_post("post.md", **post_metadata(title="Markdown Post"))
    (blog_dir / "notes.txt").write_text("not a post", encoding="utf-8")

    blogs = get_all_blogs()

    assert [blog["title"] for blog in blogs] == ["Markdown Post"]


def test_get_all_blogs_applies_defaults_for_missing_metadata(write_post):
    write_post("post.md", slug="sparse-post", draft=False, tags="stories")

    blog = get_all_blogs()[0]

    assert blog["title"] == "Untitled"
    assert blog["author"] == "Unknown"
    assert blog["slug"] == "sparse-post"


def test_get_all_blogs_excludes_draft_posts(write_post):
    write_post("published.md", **post_metadata(title="Published", draft=False))
    write_post("draft.md", **post_metadata(title="Draft", slug="draft", draft=True))

    titles = [blog["title"] for blog in get_all_blogs()]

    assert titles == ["Published"]


def test_get_all_blogs_treats_string_false_as_published(write_post):
    write_post("published.md", **post_metadata(title="Published", draft="false"))

    assert [blog["title"] for blog in get_all_blogs()] == ["Published"]


def test_get_blog_by_slug_is_case_insensitive_and_trims_whitespace(write_post):
    write_post("post.md", **post_metadata(slug="My-Post", title="My Post"))

    blog = get_blog_by_slug("  my-post  ")

    assert blog is not None
    assert blog["title"] == "My Post"


def test_get_blog_by_slug_returns_none_when_missing(write_post):
    write_post("post.md", **post_metadata(slug="my-post"))

    assert get_blog_by_slug("does-not-exist") is None
