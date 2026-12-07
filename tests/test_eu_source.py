from funding_scout.sources.eu import _clean_html, _first


def test_clean_html_removes_tags_and_spaces():
    assert _clean_html("<p>Hello   <b>world</b></p>") == "Hello world"


def test_clean_html_handles_empty():
    assert _clean_html(None) is None
    assert _clean_html("") is None


def test_first_returns_first_list_value():
    assert _first({"title": ["A", "B"]}, "title") == "A"
    assert _first({"title": []}, "title") is None
    assert _first({}, "title") is None
