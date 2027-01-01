from datetime import date
from pathlib import Path

from botocore.client import BaseClient

from wiki_spikes.storage import day_key, list_days, upload_day


def test_list_days_is_empty_for_a_new_bucket(client: BaseClient, bucket: str) -> None:
    assert list_days(client, bucket) == []


def test_list_days_returns_oldest_first(
    client: BaseClient, bucket: str, tmp_path: Path
) -> None:
    parquet_path = tmp_path / "views.parquet"
    parquet_path.write_bytes(b"views")

    upload_day(client, bucket, date(2027, 1, 1), parquet_path)
    upload_day(client, bucket, date(2026, 12, 31), parquet_path)

    assert list_days(client, bucket) == [date(2026, 12, 31), date(2027, 1, 1)]


def test_uploading_a_day_twice_keeps_only_the_new_file(
    client: BaseClient, bucket: str, tmp_path: Path
) -> None:
    day = date(2026, 12, 24)
    parquet_path = tmp_path / "views.parquet"

    parquet_path.write_bytes(b"old")
    upload_day(client, bucket, day, parquet_path)
    parquet_path.write_bytes(b"new")
    upload_day(client, bucket, day, parquet_path)

    stored = client.get_object(Bucket=bucket, Key=day_key(day))
    assert list_days(client, bucket) == [day]
    assert stored["Body"].read() == b"new"
