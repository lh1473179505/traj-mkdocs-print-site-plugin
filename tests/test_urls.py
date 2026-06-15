import pytest

from mkdocs_print_site_plugin.urls import (
    fix_href_links,
    update_anchor_ids,
    fix_image_src,
    get_page_key,
    is_external,
    is_attachment,
)


def test_get_page_key():
    """
    Test page key.
    """
    assert get_page_key("index.html") == "index"
    assert get_page_key("/") == "index"
    assert get_page_key("abc/") == "abc"
    assert get_page_key("abc.html") == "abc"
    assert get_page_key("/folder/subfolder/index.html") == "folder-subfolder-index"


def test_is_external():
    """
    Test.
    """
    assert is_external("https://www.google.com")
    assert is_external("mailto:me@abc.com")
    assert not is_external("/index.html")
    assert not is_external("index.html")


def test_is_attachment():
    """
    Test.
    """
    assert is_attachment("/file.py")
    assert is_attachment("../files/file.xlsx")
    assert not is_attachment("https://www.google.com")
    assert not is_attachment("../")
    assert not is_attachment("../page/subpage.html#md")


def test_fix_href_links():
    """
    Test.
    """
    html = '<h1><a href="page.html#anchor-link">the link</a></h1>'
    result = '<h1><a href="#page-anchor-link">the link</a></h1>'
    assert fix_href_links(html, "this_page", "/") == result

    html = '<a href="test"'
    result = '<a href="#test"'
    assert fix_href_links(html, "this_page", "/") == result

    html = '<li><a href="a/">page a</a></li><li><a href="z/">page z</a></li>'
    result = '<li><a href="#a">page a</a></li><li><a href="#z">page z</a></li>'
    assert fix_href_links(html, "this_page", "/") == result

    html = '<li><a class = "bla" href="z/">page z</a></li>'
    result = '<li><a class = "bla" href="#z">page z</a></li>'
    assert fix_href_links(html, "this_page", "/") == result

    html = '<li><a class = "bla" href="#section">page z</a></li>'
    result = '<li><a class = "bla" href="#this_page-section">page z</a></li>'
    assert fix_href_links(html, "this_page", "/") == result

    html = '<li><a class = "bla" href="../z.html#anchor">page z</a></li>'
    result = '<li><a class = "bla" href="#z-anchor">page z</a></li>'
    assert fix_href_links(html, "this_page", "/") == result

    html = '<li><a class = "bla" href="z/#section">page z</a></li>'
    result = '<li><a class = "bla" href="#z-section">page z</a></li>'
    assert fix_href_links(html, "this_page", "/") == result

    html = '<li><a class = "bla" href="../../../z.html">page z</a></li>'
    result = '<li><a class = "bla" href="#z">page z</a></li>'
    assert fix_href_links(html, "this_page", "/") == result

    html = '<li><a class = "bla" href="../Section1/#reference">page z</a></li>'
    result = '<li><a class = "bla" href="#chapter1-section1-reference">page z</a></li>'
    assert fix_href_links(html, "this_page", "/Chapter1/Section2/") == result

    html = "<td>Wraps the hero teaser (if available)</td>\n</tr>\n<tr>\n<td><code>htmltitle</code></td>\n<td>Wraps the <code><title></code> tag</td>\n</tr>\n<tr>\n<td><code>libs</code></td>\n<td>Wraps"  # noqa
    result = fix_href_links(html, "this_page", "/")
    assert result == html


def test_update_anchor_ids_noupdate():
    """
    Test.
    """
    # Make sure no changes are made
    htmls = [
        '<h1><a href="page.html#anchor-link">the link</a></h1>',
        '<a href="test"',
        '<li><a href="a/">page a</a></li><li><a href="z/">page z</a></li>',
        '<li><a class = "bla" href="z/">page z</a></li>',
        "<td>Wraps the hero teaser (if available)</td>\n</tr>\n<tr>\n<td><code>htmltitle</code></td>\n<td>Wraps the <code><title></code> tag</td>\n</tr>\n<tr>\n<td><code>libs</code></td>\n<td>Wraps",  # noqa
        '<h1>no "id" here</h1>',
        '<input id="hello">blabla</input>',
        '<input class="something" id="hello">blabla</input>',
    ]

    for html in htmls:
        assert update_anchor_ids(html, "this_page") == html


@pytest.mark.parametrize(
    "html_element", ["h1", "h2", "h3", "h4", "h5", "h6", "li", "sup"]
)
def test_update_anchor_ids(html_element):
    """
    Test changing ids.
    """
    html = '<%s id="a-section-on-something">A Section on something</%s>' % (
        html_element,
        html_element,
    )
    result = '<%s id="this_page-a-section-on-something">A Section on something</%s>' % (
        html_element,
        html_element,
    )
    assert update_anchor_ids(html, "this_page") == result

    # Make sure changes are made
    html = (
        '<%s class="something" id="a-section-on-something">A Section on something</%s>'
        % (
            html_element,
            html_element,
        )
    )
    result = '<%s class="something" id="this_page-a-section-on-something">A Section on something</%s>' % (
        html_element,
        html_element,
    )
    assert update_anchor_ids(html, "this_page") == result


class TestUpdateAnchorIdsStructural:
    """Ensure structural/layout element IDs are never rewritten."""

    def test_div_id_content_unchanged(self):
        html = '<div id="content"><h1 id="title">Hello</h1></div>'
        result = update_anchor_ids(html, "page")
        assert 'id="content"' in result
        assert 'id="page-content"' not in result

    def test_section_id_outer_unchanged(self):
        html = '<section id="outer"><p>text</p></section>'
        assert update_anchor_ids(html, "page") == html

    def test_nav_id_unchanged(self):
        html = '<nav id="sidebar">menu</nav>'
        assert update_anchor_ids(html, "page") == html

    def test_main_id_unchanged(self):
        html = '<main id="main-content">body</main>'
        assert update_anchor_ids(html, "page") == html

    @pytest.mark.parametrize("tag", ["div", "section", "nav", "main", "aside", "footer", "header", "span", "p"])
    def test_structural_tags_never_prefixed(self, tag):
        html = f'<{tag} id="some-id">content</{tag}>'
        assert update_anchor_ids(html, "mypage") == html


class TestUpdateAnchorIdsCrossBoundary:
    """Regression: regex must not cross > boundaries to steal IDs from other tags."""

    def test_li_before_div_id(self):
        """An <li> preceding a <div id=...> must not cause the div's ID to be prefixed."""
        html = '<li class="nav-item"><div id="content">stuff</div></li>'
        result = update_anchor_ids(html, "pg")
        assert 'id="content"' in result
        assert 'id="pg-content"' not in result

    def test_h1_before_section_id(self):
        """An <h1> preceding a <section id=...> must not cause the section's ID to be prefixed."""
        html = '<h1 class="title">Title</h1><section id="outer">body</section>'
        result = update_anchor_ids(html, "pg")
        assert 'id="outer"' in result
        assert 'id="pg-outer"' not in result

    def test_h2_before_div_id_content(self):
        html = '<h2 class="x">Sub</h2><div id="content">text</div>'
        result = update_anchor_ids(html, "pg")
        assert 'id="content"' in result


class TestUpdateAnchorIdsAttributePreservation:
    """Verify that attribute order and unrelated attributes are preserved on rewritten tags."""

    def test_class_before_id_preserved(self):
        html = '<h1 class="title" id="intro">Intro</h1>'
        result = update_anchor_ids(html, "pg")
        assert result == '<h1 class="title" id="pg-intro">Intro</h1>'

    def test_multiple_attrs_preserved(self):
        html = '<h2 data-level="2" class="anchor" id="setup" tabindex="-1">Setup</h2>'
        result = update_anchor_ids(html, "page")
        assert result == '<h2 data-level="2" class="anchor" id="page-setup" tabindex="-1">Setup</h2>'

    def test_id_only_attr(self):
        html = '<h3 id="faq">FAQ</h3>'
        result = update_anchor_ids(html, "docs")
        assert result == '<h3 id="docs-faq">FAQ</h3>'

    def test_sup_with_class(self):
        html = '<sup class="footnote-ref" id="fn1">1</sup>'
        result = update_anchor_ids(html, "intro")
        assert result == '<sup class="footnote-ref" id="intro-fn1">1</sup>'

    def test_li_with_id_and_class(self):
        html = '<li class="footnote" id="fn-note1">Note text</li>'
        result = update_anchor_ids(html, "chapter")
        assert result == '<li class="footnote" id="chapter-fn-note1">Note text</li>'

    def test_class_attribute_not_corrupted(self):
        """If class value equals id value, only the id attribute should be changed."""
        html = '<h1 class="intro" id="intro">Intro</h1>'
        result = update_anchor_ids(html, "pg")
        assert result == '<h1 class="intro" id="pg-intro">Intro</h1>'


def test_fix_image_src():
    """
    Test fixing image source.
    """
    # Make sure no changes are made

    html = '<h1><a href="page.html#anchor-link">the link</a></h1>'
    assert fix_image_src(html, "this_page", True) == html

    html = '<a href="test"'
    assert fix_image_src(html, "this_page", True) == html

    html = '<li><a href="a/">page a</a></li><li><a href="z/">page z</a></li>'
    assert fix_image_src(html, "this_page", True) == html

    html = '<li><a class = "bla" href="z/">page z</a></li>'
    assert fix_image_src(html, "this_page", True) == html

    html = "<td>Wraps the hero teaser (if available)</td>\n</tr>\n<tr>\n<td><code>htmltitle</code></td>\n<td>Wraps the <code><title></code> tag</td>\n</tr>\n<tr>\n<td><code>libs</code></td>\n<td>Wraps"  # noqa
    assert fix_image_src(html, "this_page", True) == html

    # Make sure absolute urls stay intact
    html = '<img src="/img.png">'
    assert fix_image_src(html, "this_page", False) == html

    # Make sure base64 images stay intact
    html = '<img src="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAABgAAAAYCAYAAADgdz34AAAABHNCSVQICAgIfAhkiAAAAAlwSFlzAAAApgAAAKYB3X3/OAAAABl0RVh0U29mdHdhcmUAd3d3Lmlua3NjYXBlLm9yZ5vuPBoAAANCSURBVEiJtZZPbBtFFMZ/M7ubXdtdb1xSFyeilBapySVU8h8OoFaooFSqiihIVIpQBKci6KEg9Q6H9kovIHoCIVQJJCKE1ENFjnAgcaSGC6rEnxBwA04Tx43t2FnvDAfjkNibxgHxnWb2e/u992bee7tCa00YFsffekFY+nUzFtjW0LrvjRXrCDIAaPLlW0nHL0SsZtVoaF98mLrx3pdhOqLtYPHChahZcYYO7KvPFxvRl5XPp1sN3adWiD1ZAqD6XYK1b/dvE5IWryTt2udLFedwc1+9kLp+vbbpoDh+6TklxBeAi9TL0taeWpdmZzQDry0AcO+jQ12RyohqqoYoo8RDwJrU+qXkjWtfi8Xxt58BdQuwQs9qC/afLwCw8tnQbqYAPsgxE1S6F3EAIXux2oQFKm0ihMsOF71dHYx+f3NND68ghCu1YIoePPQN1pGRABkJ6Bus96CutRZMydTl+TvuiRW1m3n0eDl0vRPcEysqdXn+jsQPsrHMquGeXEaY4Yk4wxWcY5V/9scqOMOVUFthatyTy8QyqwZ+kDURKoMWxNKr2EeqVKcTNOajqKoBgOE28U4tdQl5p5bwCw7BWquaZSzAPlwjlithJtp3pTImSqQRrb2Z8PHGigD4RZuNX6JYj6wj7O4TFLbCO/Mn/m8R+h6rYSUb3ekokRY6f/YukArN979jcW+V/S8g0eT/N3VN3kTqWbQ428m9/8k0P/1aIhF36PccEl6EhOcAUCrXKZXXWS3XKd2vc/TRBG9O5ELC17MmWubD2nKhUKZa26Ba2+D3P+4/MNCFwg59oWVeYhkzgN/JDR8deKBoD7Y+ljEjGZ0sosXVTvbc6RHirr2reNy1OXd6pJsQ+gqjk8VWFYmHrwBzW/n+uMPFiRwHB2I7ih8ciHFxIkd/3Omk5tCDV1t+2nNu5sxxpDFNx+huNhVT3/zMDz8usXC3ddaHBj1GHj/As08fwTS7Kt1HBTmyN29vdwAw+/wbwLVOJ3uAD1wi/dUH7Qei66PfyuRj4Ik9is+hglfbkbfR3cnZm7chlUWLdwmprtCohX4HUtlOcQjLYCu+fzGJH2QRKvP3UNz8bWk1qMxjGTOMThZ3kvgLI5AzFfo379UAAAAASUVORK5CYII=">'
    assert fix_image_src(html, "this_page", False) == html
    
    # Make sure changes are made
    html = '<img src="../appendix/table.png">'
    result = '<img src="../appendix/table.png">'
    assert fix_image_src(html, "this_page", False) == result

    result = '<img src="../../appendix/table.png">'
    assert fix_image_src(html, "this_page", True) == result
