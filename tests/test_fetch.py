from datetime import date
from pathlib import Path

import httpx
import pytest

from wiki_spikes.fetch import NotPublishedError, download_day


def reply_with(monkeypatch: pytest.MonkeyPatch, status_code: int) -> None:
    """Make every request get this status code, without using the network."""
    transport = httpx.MockTransport(lambda request: httpx.Response(status_code))
    monkeypatch.setattr(httpx, "stream", httpx.Client(transport=transport).stream)


def test_missing_file_is_not_published_yet(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    reply_with(monkeypatch, 404)

    with pytest.raises(NotPublishedError, match="2027-01-01"):
        download_day(date(2027, 1, 1), tmp_path)


def test_server_error_is_not_mistaken_for_a_late_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    reply_with(monkeypatch, 503)

    with pytest.raises(httpx.HTTPStatusError):
        download_day(date(2027, 1, 1), tmp_path)
