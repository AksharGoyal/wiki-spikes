import bz2
from pathlib import Path

from wiki_spikes.clean import extract_english, read_views

ENGLISH_CAT = b"en.wikipedia Cat 6678 desktop 70 A70\n"
ENGLISH_DOG = b'en.wikipedia "Dog" null mobile-web 50 B50\n'
FRENCH_CAT = b"fr.wikipedia Chat 1234 desktop 90 C90\n"
MISSING_ID = b"en.wikipedia Fox desktop 30 E30\n"
SIMILAR_NAME = b"en.wikipedia.extra Cat 1 desktop 5 D5\n"


def test_extract_english_keeps_only_english_wikipedia(tmp_path: Path) -> None:
    raw_path = tmp_path / "raw.bz2"
    text_path = tmp_path / "english.txt"
    lines = ENGLISH_CAT + FRENCH_CAT + SIMILAR_NAME + ENGLISH_DOG
    raw_path.write_bytes(bz2.compress(lines))

    extract_english(raw_path, text_path)

    assert text_path.read_bytes() == ENGLISH_CAT + ENGLISH_DOG


def test_read_views_keeps_every_row_and_odd_titles(tmp_path: Path) -> None:
    text_path = tmp_path / "english.txt"
    text_path.write_bytes(ENGLISH_CAT + ENGLISH_DOG)

    views = read_views(text_path).select("title", "views").collect()

    assert views.rows() == [("Cat", 70), ('"Dog"', 50)]


def test_read_views_keeps_broken_lines_for_checking(tmp_path: Path) -> None:
    text_path = tmp_path / "english.txt"
    text_path.write_bytes(ENGLISH_CAT + MISSING_ID)

    views = read_views(text_path).select("title", "access", "views").collect()

    assert views.rows() == [("Cat", "desktop", 70), ("Fox", "30", None)]
