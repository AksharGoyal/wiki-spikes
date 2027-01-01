"""Download one day of Wikipedia pageviews from Wikimedia."""

import argparse
import time
from datetime import date
from pathlib import Path

import httpx

BASE_URL = "https://dumps.wikimedia.org/other/pageview_complete"
USER_AGENT = "wiki-spikes/0.1.0 (https://github.com/AksharGoyal/wiki-spikes)"
CHUNK_BYTES = 1024 * 1024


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
    Raise httpx.HTTPError if the server replies with an error, such as 404, or the
    connection fails, and ValueError if the size differs from Content-Length.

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


def describe_download(size_bytes: int, seconds: float) -> str:
    """Return a one-line summary of a finished download, with 1 MB as 1,000,000 bytes.

    Preconditions:
    - seconds > 0

    >>> describe_download(486_000_000, 900.0)
    '486.0 MB in 900.0 s (0.54 MB/s)'
    """
    megabytes = size_bytes / 1_000_000
    megabytes_per_second = megabytes / seconds
    return f"{megabytes:.1f} MB in {seconds:.1f} s ({megabytes_per_second:.2f} MB/s)"


def main() -> None:
    """Download the day given on the command line and print how long it took."""
    parser = argparse.ArgumentParser(description="Download one day of pageviews.")
    parser.add_argument(
        "day", type=date.fromisoformat, help="day to download, as YYYY-MM-DD"
    )
    args = parser.parse_args()

    dest_dir = Path("data")
    dest_dir.mkdir(exist_ok=True)

    start = time.perf_counter()
    path = download_day(args.day, dest_dir)
    seconds = time.perf_counter() - start
    print(describe_download(path.stat().st_size, seconds))


if __name__ == "__main__":
    main()
