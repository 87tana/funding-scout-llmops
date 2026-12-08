from bs4 import BeautifulSoup

from funding_scout.sources.bmftr import _extract_text, _extract_title, _read_seed_file


def test_read_seed_file_skips_rows_without_url_and_empty_deadline_is_none(tmp_path):
    seed = tmp_path / "seed.csv"
    seed.write_text(
        "url,deadline\nhttps://example.org/a,2027-01-18\nhttps://example.org/b,\n,2027-02-01\n",
        encoding="utf-8",
    )
    assert _read_seed_file(seed) == [
        ("https://example.org/a", "2027-01-18"),
        ("https://example.org/b", None),
    ]


def test_extract_title_prefers_meta_description():
    html = (
        "<html><head><title>Homepage - BMFTR</title>"
        '<meta name="description" content="Richtlinie  zur Foerderung"></head></html>'
    )
    assert _extract_title(BeautifulSoup(html, "html.parser")) == "Richtlinie zur Foerderung"


def test_extract_title_falls_back_to_title_tag():
    soup = BeautifulSoup("<html><head><title>Only title</title></head></html>", "html.parser")
    assert _extract_title(soup) == "Only title"


def test_extract_text_removes_menu_and_cookie_banner():
    html = (
        "<html><body><main><nav>Menu</nav>"
        '<section class="cookie-banner">Accept cookies</section>'
        "<h1>Call A</h1><p>Deadline soon</p></main></body></html>"
    )
    assert _extract_text(BeautifulSoup(html, "html.parser")) == "Call A Deadline soon"
