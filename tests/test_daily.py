import bz2
import io
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import polars as pl
import pytest
from botocore.client import BaseClient

from wiki_spikes import daily
from wiki_spikes.fetch import NotPublishedError
from wiki_spikes.storage import day_key, list_days


@pytest.fixture
def downloads(monkeypatch: pytest.MonkeyPatch) -> list[date]:
    """Replace the real download with a tiny file, and record the days asked for."""
    days: list[date] = []

    def fake_download(day: date, dest_dir: Path) -> Path:
        days.append(day)
        raw_path = dest_dir / "raw.bz2"
        raw_path.write_bytes(bz2.compress(b"en.wikipedia Cat 6678 desktop 200 A200\n"))
        return raw_path

    monkeypatch.setattr(daily, "download_day", fake_download)
    return days


def test_run_day_stores_the_cleaned_file(
    client: BaseClient, bucket: str, downloads: list[date]
) -> None:
    day = date(2026, 12, 31)

    daily.run_day(client, bucket, day)

    stored = client.get_object(Bucket=bucket, Key=day_key(day))
    assert pl.read_parquet(io.BytesIO(stored["Body"].read())).rows() == [("Cat", 200)]


def test_second_run_downloads_nothing(
    client: BaseClient,
    bucket: str,
    downloads: list[date],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(daily, "make_client", lambda: client)
    monkeypatch.setenv("R2_BUCKET", bucket)
    monkeypatch.setattr("sys.argv", ["daily", "--days", "2"])

    daily.main()
    daily.main()

    assert len(downloads) == 2
    assert list_days(client, bucket) == downloads


def run_main_with_unpublished_day(
    client: BaseClient, bucket: str, monkeypatch: pytest.MonkeyPatch, days_ago: int
) -> None:
    """Run main for the last 4 days, where the file from days_ago doesn't exist."""
    unpublished = datetime.now(UTC).date() - timedelta(days=days_ago)
    download = daily.download_day

    def download_if_published(day: date, dest_dir: Path) -> Path:
        if day == unpublished:
            raise NotPublishedError(f"{day} is not published yet")
        return download(day, dest_dir)

    monkeypatch.setattr(daily, "download_day", download_if_published)
    monkeypatch.setattr(daily, "make_client", lambda: client)
    monkeypatch.setenv("R2_BUCKET", bucket)
    monkeypatch.setattr("sys.argv", ["daily", "--days", "4"])
    daily.main()


def test_late_file_is_left_for_the_next_run(
    client: BaseClient,
    bucket: str,
    downloads: list[date],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    run_main_with_unpublished_day(client, bucket, monkeypatch, days_ago=1)

    assert len(list_days(client, bucket)) == 3


def test_overdue_file_fails_after_storing_the_other_days(
    client: BaseClient,
    bucket: str,
    downloads: list[date],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with pytest.raises(SystemExit) as error:
        run_main_with_unpublished_day(client, bucket, monkeypatch, days_ago=4)

    overdue = datetime.now(UTC).date() - timedelta(days=4)
    assert str(overdue) in str(error.value)
    assert len(list_days(client, bucket)) == 3
