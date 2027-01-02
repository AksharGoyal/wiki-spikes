"""Fetch, clean and upload every recent day that isn't in the bucket yet."""

import argparse
import os
import sys
import tempfile
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path

from botocore.client import BaseClient

from wiki_spikes.clean import clean_day
from wiki_spikes.fetch import NotPublishedError, download_day
from wiki_spikes.storage import day_key, list_days, make_client, upload_day

MAX_DELAY = timedelta(hours=48)


def find_missing_days(stored: list[date], last_day: date, count: int) -> list[date]:
    """Return the days not in stored, out of the count days ending on last_day.

    The oldest day comes first.

    Preconditions:
    - count >= 1

    >>> stored = [date(2026, 12, 29), date(2026, 12, 31)]
    >>> missing = find_missing_days(stored, last_day=date(2027, 1, 1), count=4)
    >>> [str(day) for day in missing]
    ['2026-12-30', '2027-01-01']
    """
    wanted = [last_day - timedelta(days=ago) for ago in reversed(range(count))]
    return [day for day in wanted if day not in stored]


def is_overdue(day: date, now: datetime) -> bool:
    """Return whether day ended more than MAX_DELAY ago, so its file should exist.

    Preconditions:
    - now is in UTC

    >>> now = datetime(2027, 1, 5, 7, tzinfo=UTC)
    >>> is_overdue(date(2027, 1, 4), now)  # ended 7 hours ago
    False
    >>> is_overdue(date(2027, 1, 2), now)  # ended 55 hours ago
    True
    """
    day_end = datetime.combine(day + timedelta(days=1), time.min, tzinfo=UTC)
    return now - day_end > MAX_DELAY


def run_day(client: BaseClient, bucket: str, day: date) -> None:
    """Fetch, clean and upload one day, leaving no files behind."""
    with tempfile.TemporaryDirectory() as temp_dir:
        work_dir = Path(temp_dir)
        parquet_path = work_dir / "views.parquet"

        raw_path = download_day(day, work_dir)
        clean_day(raw_path, parquet_path)
        upload_day(client, bucket, day, parquet_path)
        print(f"Uploaded {day_key(day)}")


def main() -> None:
    """Fill in the missing days, up to yesterday in UTC.

    Skip a day that isn't published yet. If it is overdue, still store the other
    days, then exit with an error.
    """
    parser = argparse.ArgumentParser(description="Store every missing recent day.")
    parser.add_argument(
        "--days", type=int, default=7, help="how many days back to check (default: 7)"
    )
    args = parser.parse_args()

    client = make_client()
    bucket = os.environ["R2_BUCKET"]
    now = datetime.now(UTC)
    yesterday = now.date() - timedelta(days=1)

    missing_days = find_missing_days(list_days(client, bucket), yesterday, args.days)
    overdue_days: list[date] = []
    for day in missing_days:
        print(f"Running {day}")
        try:
            run_day(client, bucket, day)
        except NotPublishedError as error:
            print(error)
            if is_overdue(day, now):
                overdue_days.append(day)

    if overdue_days:
        sys.exit(f"Overdue: {', '.join(map(str, overdue_days))}")


if __name__ == "__main__":
    main()
