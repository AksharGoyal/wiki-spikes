from datetime import date
from pathlib import Path

import httpx
import pytest

from wiki_spikes.fetch import MAX_ATTEMPTS, NotPublishedError, download_day

DAY = date(2027, 1, 1)


@pytest.fixture(autouse=True)
def no_waiting(monkeypatch: pytest.MonkeyPatch) -> None:
    """Skip the waits between attempts."""
    monkeypatch.setattr(download_day.retry, "sleep", lambda seconds: None)


def reply_with(
    monkeypatch: pytest.MonkeyPatch, *replies: httpx.Response | Exception
) -> list[httpx.Request]:
    """Answer each request with the next reply, and return the requests made."""
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        reply = replies[len(requests)]
        requests.append(request)
        if isinstance(reply, Exception):
            raise reply
        return reply

    client = httpx.Client(transport=httpx.MockTransport(answer))
    monkeypatch.setattr(httpx, "stream", client.stream)
    return requests


def test_missing_file_is_not_published_yet(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    requests = reply_with(monkeypatch, httpx.Response(404))

    with pytest.raises(NotPublishedError, match="2027-01-01"):
        download_day(DAY, tmp_path)

    assert len(requests) == 1


def test_temporary_errors_are_tried_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    reply_with(
        monkeypatch,
        httpx.Response(503),
        httpx.ReadTimeout("too slow"),
        httpx.Response(200, content=b"views"),
    )

    path = download_day(DAY, tmp_path)

    assert path.read_bytes() == b"views"
    assert list(tmp_path.iterdir()) == [path]


def test_lasting_server_error_stops_after_the_last_attempt(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    replies = [httpx.Response(503) for _ in range(MAX_ATTEMPTS)]
    requests = reply_with(monkeypatch, *replies)

    with pytest.raises(httpx.HTTPStatusError):
        download_day(DAY, tmp_path)

    assert len(requests) == MAX_ATTEMPTS


def test_refused_request_is_not_tried_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    requests = reply_with(monkeypatch, httpx.Response(403))

    with pytest.raises(httpx.HTTPStatusError):
        download_day(DAY, tmp_path)

    assert len(requests) == 1
