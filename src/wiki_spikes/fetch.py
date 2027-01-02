"""Download one day of Wikipedia pageviews from Wikimedia."""

from datetime import date
from pathlib import Path

import httpx

BASE_URL = "https://dumps.wikimedia.org/other/pageview_complete"
USER_AGENT = "wiki-spikes/0.1.0 (https://github.com/AksharGoyal/wiki-spikes)"
CHUNK_BYTES = 1024 * 1024


class NotPublishedError(Exception):
    """Wikimedia has no file for this day yet."""


def build_url(day: date) -> str:
    """Return the address of Wikimedia's user pageview file for day.

    >>> build_url(date(2026, 12, 24))
    'https://dumps.wikimedia.org/other/pageview_complete/2026/2026-12/pageviews-20261224-user.bz2'
    >>> build_url(date(2027, 1, 5))
    'https://dumps.wikimedia.org/other/pageview_complete/2027/2027-01/pageviews-20270105-user.bz2'
    """
    return f"{BASE_URL}/{day:%Y}/{day:%Y-%m}/pageviews-{day:%Y%m%d}-user.bz2"


def download_day(day: date, dest_dir: Path) -> Path:
    """Download the pageview file for day into dest_dir and return its path.

    The file only gets its final name once every byte has arrived.
    Raise NotPublishedError if the file doesn't exist yet, httpx.HTTPError if the
    server replies with another error or the connection fails, and ValueError if the
    size differs from Content-Length.

    Preconditions:
    - dest_dir exists
    """
    url = build_url(day)
    name = url.rsplit("/", 1)[-1]
    final_path = dest_dir / name
    part_path = dest_dir / f"{name}.part"

    with httpx.stream(
        "GET", url, headers={"User-Agent": USER_AGENT}, timeout=30
    ) as response:
        if response.status_code == httpx.codes.NOT_FOUND:
            raise NotPublishedError(f"{day} is not published yet")
        response.raise_for_status()
        expected_bytes = int(response.headers["Content-Length"])
        with part_path.open("wb") as file:
            for chunk in response.iter_bytes(chunk_size=CHUNK_BYTES):
                file.write(chunk)

    actual_bytes = part_path.stat().st_size
    if actual_bytes != expected_bytes:
        raise ValueError(f"{name}: expected {expected_bytes} bytes, got {actual_bytes}")

    part_path.replace(final_path)
    return final_path
