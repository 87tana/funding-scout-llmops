from funding_scout.sources.dfg import _extract_text, _parse_feed

SAMPLE_FEED = b"""<?xml version="1.0"?>
<rss version="2.0"><channel>
<item><title> Call A </title><link>https://example.org/a</link></item>
<item><title>Item without link</title></item>
</channel></rss>"""

SAMPLE_HTML = """
<html><body>
<header>Menu Home</header>
<main id="main-content"><h1>Call   A</h1><p>Deadline: soon</p></main>
<section class="cookie-banner">Accept cookies</section>
</body></html>
"""


def test_parse_feed_keeps_only_items_with_title_and_link():
    assert _parse_feed(SAMPLE_FEED) == [("Call A", "https://example.org/a")]


def test_extract_text_keeps_only_main_content():
    text = _extract_text(SAMPLE_HTML)
    assert text == "Call A Deadline: soon"
    assert "Menu" not in text
    assert "cookies" not in text


def test_extract_text_without_main_returns_none():
    assert _extract_text("<html><body><p>x</p></body></html>") is None
