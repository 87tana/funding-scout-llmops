from importlib.metadata import version
from pathlib import Path

import funding_scout


def test_package_imports():
    assert funding_scout is not None


def test_version_matches_file():
    expected = Path("version.txt").read_text().strip()
    assert version("funding-scout") == expected
