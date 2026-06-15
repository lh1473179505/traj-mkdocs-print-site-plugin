"""
Test that builds with different setting succeed.

Note that pytest offers a `tmp_path`.

You can reproduce locally with:

```python
%load_ext autoreload
%autoreload 2
import os
import tempfile
import shutil
from pathlib import Path
tmp_path = Path(tempfile.gettempdir()) / 'pytest-table-builder'
if os.path.exists(tmp_path):
    shutil.rmtree(tmp_path)
os.mkdir(tmp_path)
```

"""

import re
import os
import shutil
import logging
from click.testing import CliRunner
from mkdocs.__main__ import build_command
from mkdocs.exceptions import PluginError

from mkdocs_print_site_plugin.plugin import PrintSitePlugin


def setup_clean_mkdocs_folder(mkdocs_yml_path, output_path):
    """
    Sets up a clean mkdocs directory.

    outputpath/testproject
    ├── docs/
    └── mkdocs.yml

    Args:
        mkdocs_yml_path (Path): Path of mkdocs.yml file to use
        output_path (Path): Path of folder in which to create mkdocs project

    Returns:
        testproject_path (Path): Path to test project
    """
    assert os.path.exists(mkdocs_yml_path)

    testproject_path = output_path / "testproject"

    # Create empty 'testproject' folder
    if os.path.exists(str(testproject_path)):
        logging.warning(
            """This command does not work on windows.
        Refactor your test to use setup_clean_mkdocs_folder() only once"""
        )
        shutil.rmtree(str(testproject_path))

    # Copy correct mkdocs.yml file and our test 'docs/'
    yml_dir = os.path.dirname(mkdocs_yml_path)
    shutil.copytree(yml_dir, str(testproject_path))
    shutil.copyfile(mkdocs_yml_path, str(testproject_path / "mkdocs.yml"))

    assert os.path.exists(str(testproject_path / "mkdocs.yml"))
    return testproject_path


def build_docs_setup(testproject_path):
    """
    Runs the `mkdocs build` command.

    Args:
        testproject_path (Path): Path to test project

    Returns:
        command: Object with results of command
    """
    cwd = os.getcwd()
    os.chdir(str(testproject_path))

    try:
        run = CliRunner().invoke(build_command, catch_exceptions=True)
        os.chdir(cwd)
        return run
    except:
        os.chdir(cwd)
        raise


def check_build(tmp_path, project_mkdocs, exit_code=0):
    """
    Test to make sure build fails or succeeds.
    """
    tmp_proj = setup_clean_mkdocs_folder(
        "tests/fixtures/projects/%s" % project_mkdocs, tmp_path
    )
    result = build_docs_setup(tmp_proj)

    msg = "cwd: %s, result: %s, exception: %s, exc_info: %s" % (
        os.getcwd(),
        result,
        result.exception,
        result.exc_info,
    )
    assert result.exit_code == exit_code, msg
    return tmp_proj


def text_in_page(tmp_proj, page_path, text):
    """
    Test if string exists in page.
    """
    page = tmp_proj / "site" / page_path
    assert page.exists(), "%s does not exist" % page_path
    contents = page.read_text(encoding="utf-8")
    return re.search(text, contents)


# Tests ####
def test_readthedocs(tmp_path):
    """
    Test.
    """
    check_build(tmp_path, "basic/mkdocs_readthedocs.yml")


def test_windmill(tmp_path):
    """
    Test.
    """
    check_build(tmp_path, "basic/mkdocs_windmill.yml")


def test_no_toc(tmp_path):
    """
    Test.
    """
    prj_path = check_build(tmp_path, "basic/mkdocs_no_toc.yml")

    # Table of contents should NOT be there
    assert not text_in_page(
        prj_path, "print_page/index.html", '<div id="print-page-toc"'
    )


def test_add_to_nav_works(tmp_path):
    """
    Test.
    """
    prj_path = check_build(tmp_path, "basic/mkdocs_addtonav_false.yml")

    # print page should not be in navigation
    assert not text_in_page(prj_path, "index.html", 'class="nav-link">Print Site</a>')


def test_basic_build(tmp_path):
    """
    Test.
    """
    prj_path = check_build(tmp_path, "basic/mkdocs.yml")

    # Print page should be in the navigation
    assert text_in_page(prj_path, "index.html", 'class="nav-link">Print Site</a>')

    # Table of contents should be there
    assert text_in_page(prj_path, "print_page/index.html", '<div id="print-page-toc"')

    # Make sure all 3 pages are combined and present
    assert text_in_page(
        prj_path, "print_page/index.html", '<h1 id="index-homepage">Homepage'
    )
    assert text_in_page(prj_path, "print_page/index.html", '<h1 id="a-a">A<')
    assert text_in_page(prj_path, "print_page/index.html", '<h1 id="z-z">Z')


def test_basic_build2(tmp_path):
    """
    Test.
    """
    prj_path = check_build(tmp_path, "basic/mkdocs_no_directory_urls.yml")

    # Print page should be in the navigation
    assert text_in_page(prj_path, "index.html", 'class="nav-link">Print Site</a>')

    # Table of contents should be there
    assert text_in_page(prj_path, "print_page.html", '<div id="print-page-toc"')

    # Make sure all 3 pages are combined and present
    assert text_in_page(
        prj_path, "print_page.html", '<h1 id="index-homepage">Homepage</h1>'
    )
    assert text_in_page(prj_path, "print_page.html", '<h1 id="a-a">A</h1>')
    assert text_in_page(prj_path, "print_page.html", '<h1 id="z-z">Z</h1>')


def test_basic_build3(tmp_path):
    """
    Test.
    """
    prj_path = check_build(tmp_path, "basic/mkdocs_with_nav.yml")

    # Print page should be in the navigation
    assert text_in_page(prj_path, "index.html", 'class="nav-link">Print Site</a>')

    # Make sure all 3 pages are combined and present
    assert text_in_page(
        prj_path, "print_page/index.html", '<h1 id="index-homepage">Homepage</h1>'
    )
    assert text_in_page(prj_path, "print_page/index.html", '<h1 id="a-a">A</h1>')
    assert text_in_page(prj_path, "print_page/index.html", '<h1 id="z-z">Z</h1>')


def test_basic_build4(tmp_path):
    """
    Test.
    """
    prj_path = check_build(tmp_path, "basic/mkdocs_with_nav_and_theme.yml")

    # Print page should be in the navigation
    assert text_in_page(
        prj_path,
        "index.html",
        'href="print_page\/" class="md-nav__link"',
    )

    # Make sure all 3 pages are combined and present
    assert text_in_page(
        prj_path, "print_page/index.html", '<h1 id="index-homepage">Homepage</h1>'
    )
    assert text_in_page(prj_path, "print_page/index.html", '<h1 id="a-a">A</h1>')
    assert text_in_page(prj_path, "print_page/index.html", '<h1 id="z-z">Z</h1>')


def test_basic_build5(tmp_path):
    """
    Test extensions.
    """
    prj_path = check_build(tmp_path, "with_markdown_ext/mkdocs.yml")

    # Print page should be in the navigation
    assert text_in_page(
        prj_path,
        "index.html",
        'href="print_page/" class="md-nav__link"',
    )

    # Sample some of the pages and make sure they are present in print page
    assert text_in_page(prj_path, "print_page/index.html", "PyMdown Extensions")
    assert text_in_page(prj_path, "print_page/index.html", "Footnotes")
    assert text_in_page(prj_path, "print_page/index.html", "Page two")


def test_basic_build6(tmp_path):
    """
    Checks if adding subsection to the navigation does not break plugin.
    """
    prj_path = check_build(tmp_path, "basic/mkdocs_weird_nav.yml")

    # Print page should be in the navigation
    assert text_in_page(
        prj_path,
        "index.html",
        'href="print_page/" class="md-nav__link"',
    )

    # Make sure the subsection pages are also in the page.
    assert text_in_page(prj_path, "print_page/index.html", "Subsec 1")
    assert text_in_page(prj_path, "print_page/index.html", "Subsec 2")


def test_basic_build7(tmp_path):
    """
    Test when page does not start with h1 heading.

    As of v2.5.0, this is allowed (the plugin will add a heading to the print page)
    """
    check_build(tmp_path, "bad_headings/mkdocs.yml", exit_code=0)

def test_build_with_material_tags(tmp_path):
    """
    Test support with tags.
    """
    check_build(tmp_path, "mkdocs_material_tags/mkdocs.yml", exit_code=0)

def test_basic_disable_plugin(tmp_path):
    """
    Test disabling plugin.
    """
    prj_path = check_build(tmp_path, "basic/mkdocs_material_disabled.yml", exit_code=0)

    # make sure print page does not exist
    page = prj_path / "site" / "print_page/index.html"
    assert not page.exists(), "%s exists but should not" % page


def test_exclude_page(tmp_path):
    """
    Makes sure excluding a page works.
    """
    prj_path = check_build(tmp_path, "basic/mkdocs_do_not_print.yml")

    # Entire page is excluded, code from 'subsection1.md' should not be present
    assert not text_in_page(prj_path, "print_page/index.html", "rrI1f2gYE8V4")

    # Element in page is ignore (basically 'display: none'), should be present with the right class.
    assert text_in_page(
        prj_path,
        "print_page/index.html",
        '<p class="print-site-plugin-ignore">This paragraph is ignored, this unique code should not be found: V5lI1bUdnUI9</p>',  # noqa
    )

    # Test that globs also work for entire directories
    # subfolder/another_page.md has a code 'd1231dct9dkqwn2' that should not be present because we excluded the subfolder/ directory
    assert not text_in_page(prj_path, "print_page/index.html", "d1231dct9dkqwn2")


def test_basic_build99(tmp_path):
    """
    Test md extension.
    """
    # This is a weird test, as the markdown extension toc permalink setting seems
    # to persist across subsequent test runs..
    prj_path = check_build(tmp_path, "basic/mkdocs_toc_permalink.yml")

    # Print page should be in the navigation
    assert text_in_page(prj_path, "index.html", 'class="nav-link">Print Site</a>')

    # Make sure all 3 pages are combined and present
    assert text_in_page(
        prj_path, "print_page/index.html", '<h1 id="index-homepage">Homepage'
    )
    assert text_in_page(prj_path, "print_page/index.html", '<h1 id="a-a">A')
    assert text_in_page(prj_path, "print_page/index.html", '<h1 id="z-z">Z')


# ---------------------------------------------------------------------------
# Unit tests for the 404.html context fallback logic
# ---------------------------------------------------------------------------

def _make_plugin(extra_css=None, extra_javascript=None, use_directory_urls=True):
    """Build a minimally-initialised PrintSitePlugin for unit testing."""
    from unittest.mock import MagicMock

    plugin = PrintSitePlugin()
    plugin.config = {"enabled": True}
    plugin.context = {}
    plugin._fallback_context = {}

    # Minimal mock for the print page / file pair
    plugin.print_page = MagicMock()
    plugin.print_page.file = MagicMock()
    plugin.print_page.file.url = "print_page/index.html"

    config = {
        "extra_css": extra_css or [],
        "extra_javascript": extra_javascript or [],
        "use_directory_urls": use_directory_urls,
    }
    return plugin, config


def test_fallback_context_saved_from_normal_page():
    """
    When a non-404 template context is seen and no 404.html context
    has been captured, the plugin should store it as a fallback.
    """
    plugin, config = _make_plugin()

    context = {"page": "normal_page_context", "nav": "some_nav"}
    plugin.on_template_context(
        context.copy(), template_name="main.html", config=config
    )

    assert plugin._fallback_context.get("page") == "normal_page_context"
    # self.context should still be empty (no 404 seen yet)
    assert len(plugin.context) == 0


def test_404_context_takes_priority_over_fallback():
    """
    If a normal-page context is captured first and then 404.html arrives,
    the 404.html context must be used by on_post_build (self.context),
    while the fallback is also retained.
    """
    plugin, config = _make_plugin()

    # Normal page first
    plugin.on_template_context(
        {"page": "normal", "source": "normal"},
        template_name="main.html",
        config=config,
    )
    # Then 404.html
    plugin.on_template_context(
        {"page": "404", "source": "404"},
        template_name="404.html",
        config=config,
    )

    # 404 wins
    assert plugin.context.get("source") == "404"
    # Fallback still remembers the normal page
    assert plugin._fallback_context.get("source") == "normal"


def test_fallback_only_stores_first_normal_context():
    """
    Only the *first* normal-page context should be stored as the fallback;
    subsequent templates (e.g. sitemap.xml) must not overwrite it.
    """
    plugin, config = _make_plugin()

    plugin.on_template_context(
        {"source": "first"}, template_name="main.html", config=config
    )
    plugin.on_template_context(
        {"source": "second"}, template_name="sitemap.xml", config=config
    )

    assert plugin._fallback_context.get("source") == "first"


def test_plugin_error_when_no_context_at_all():
    """
    When neither 404.html nor any other template provides a context,
    on_post_build must still raise PluginError.
    """
    from unittest.mock import MagicMock, patch

    plugin, config = _make_plugin()
    config["site_dir"] = "/tmp/fake_site_dir"

    # Theme mock (needed if we reach rendering, which we should not)
    config["theme"] = MagicMock()

    plugin.context = {}
    plugin._fallback_context = {}

    with patch(
        "mkdocs_print_site_plugin.plugin.get_theme_name", return_value="test_theme"
    ):
        try:
            plugin.on_post_build(config)
            assert False, "Expected PluginError was not raised"
        except PluginError:
            pass  # expected


def test_fallback_context_used_when_no_404():
    """
    When no 404.html context is captured but a fallback exists,
    on_post_build should adopt the fallback instead of raising.
    """
    from unittest.mock import MagicMock, patch

    plugin, config = _make_plugin()
    config["site_dir"] = "/tmp/fake_site_dir"

    # Provide a fallback context
    plugin._fallback_context = {"page": "fallback", "source": "main_page"}
    plugin.context = {}  # no 404.html seen

    # Mock enough of the downstream rendering so on_post_build can proceed
    # past the context check.  We only care that self.context gets filled
    # from the fallback and does NOT raise PluginError.
    config["theme"] = MagicMock()
    env_mock = MagicMock()
    template_mock = MagicMock()
    template_mock.render.return_value = "<html><head></head><body></body></html>"
    env_mock.get_template.return_value = template_mock
    config["theme"].get_env.return_value = env_mock

    plugin.print_page = MagicMock()
    plugin.print_page.file = MagicMock()
    plugin.print_page.file.abs_dest_path = "/tmp/fake_site_dir/print_page/index.html"
    plugin.renderer = MagicMock()
    plugin.renderer.write_combined.return_value = ("<p>content</p>", [])
    plugin.enum_css_files = []

    with patch("mkdocs_print_site_plugin.plugin.copy_file"), \
         patch("mkdocs_print_site_plugin.plugin.write_file"):
        plugin.on_post_build(config)

    # After on_post_build, self.context should be the fallback
    assert plugin.context.get("source") == "main_page"


def test_fallback_context_normalizes_extra_css_and_js():
    """
    The fallback path must normalise extra_css / extra_javascript to
    paths relative to the print page, exactly like the 404.html path.
    """
    plugin, config = _make_plugin(
        extra_css=["css/custom.css"],
        extra_javascript=["js/custom.js"],
    )

    context = {"page": "normal"}
    plugin.on_template_context(
        context.copy(), template_name="main.html", config=config
    )

    # With use_directory_urls=True and print_page at print_page/index.html,
    # the relative URL from the print page to a root-level asset is '../...'
    assert plugin._fallback_context["extra_css"] == ["../css/custom.css"]
    assert plugin._fallback_context["extra_javascript"] == ["../js/custom.js"]
