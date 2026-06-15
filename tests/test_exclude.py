from mkdocs_print_site_plugin.exclude import exclude
import pytest


def test_exclude():

    with pytest.raises(AssertionError):
        exclude("fsdfs", "not a list")

    globs = ["index.md"]
    assert exclude("index.md", globs)

    globs = ["*.md"]
    assert exclude("index.md", globs)
    assert exclude("folder/index.md", globs)
    assert exclude("folder\\index.md", globs)

    globs = ["folder/*"]
    assert exclude("folder/index.md", globs)
    assert exclude("folder/index.md", ["folder"])
    assert not exclude("subfolder/index.md", globs)
    assert not exclude("subfolder", globs)


# ---------------------------------------------------------------------------
# Regression tests: bare-name patterns must NOT cause prefix collisions
# ---------------------------------------------------------------------------

def test_bare_name_no_prefix_collision():
    """A bare pattern like 'api' must not match 'api-guide/...' or similar."""
    # The pattern "api" should match the page "api" and anything under "api/"
    assert exclude("api", ["api"])
    assert exclude("api/index.md", ["api"])
    assert exclude("api/sub/page.md", ["api"])

    # But it must NOT match paths that merely share a string prefix
    assert not exclude("api-guide/index.md", ["api"])
    assert not exclude("api-guide.md", ["api"])
    assert not exclude("apiary/index.md", ["api"])
    assert not exclude("docs/api-guide.md", ["api"])
    assert not exclude("docs/apiary/page.md", ["api"])


def test_trailing_slash_directory_pattern():
    """A pattern ending with '/' should match everything under that directory."""
    assert exclude("api/index.md", ["api/"])
    assert exclude("api/sub/page.md", ["api/"])
    # The directory entry itself
    assert exclude("api", ["api/"])

    # Must NOT match prefix collisions
    assert not exclude("api-guide/index.md", ["api/"])
    assert not exclude("apiary/page.md", ["api/"])


def test_exact_page_and_glob_unchanged():
    """Exact page names and glob patterns keep their existing behaviour."""
    # Exact page name
    assert exclude("index.md", ["index.md"])
    assert not exclude("other.md", ["index.md"])

    # Glob patterns
    assert exclude("index.md", ["*.md"])
    assert exclude("folder/index.md", ["*.md"])
    assert exclude("folder\\index.md", ["*.md"])

    # Directory-scoped glob
    assert exclude("folder/index.md", ["folder/*"])
    assert not exclude("subfolder/index.md", ["folder/*"])


def test_windows_backslash_normalization():
    """Backslash separators in paths and patterns are normalized to '/'."""
    # Path with backslashes
    assert exclude("folder\\index.md", ["folder"])
    assert exclude("folder\\sub\\page.md", ["folder"])
    assert not exclude("folder-other\\index.md", ["folder"])

    # Pattern with backslashes
    assert exclude("folder/index.md", ["folder\\"])
    assert exclude("folder\\index.md", ["folder\\"])
    assert not exclude("folder-guide\\index.md", ["folder\\"])


def test_nested_directory_no_prefix_collision():
    """Prefix collisions in deeper paths must also be avoided."""
    assert not exclude("docs/api-reference/index.md", ["api"])
    assert not exclude("docs/api-guide/intro.md", ["api"])
    # "api" matches top-level "api" and "api/…", not "docs/api/…"
    assert not exclude("docs/api/intro.md", ["api"])
    assert not exclude("docs/api", ["api"])
    # To exclude a nested directory, use its full path as the pattern
    assert exclude("docs/api/intro.md", ["docs/api"])
    assert exclude("docs/api", ["docs/api"])
