from collections.abc import Iterator
from datetime import date
from pathlib import Path

import boto3
import pytest
from botocore.client import BaseClient
from moto import mock_aws

from wiki_spikes.storage import day_key, list_days, upload_day

BUCKET = "test-bucket"


@pytest.fixture
def client() -> Iterator[BaseClient]:
    """Give each test its own empty bucket, held in memory."""
    with mock_aws():
        client = boto3.client("s3", region_name="us-east-1")
        client.create_bucket(Bucket=BUCKET)
        yield client


def test_list_days_is_empty_for_a_new_bucket(client: BaseClient) -> None:
    assert list_days(client, BUCKET) == []


def test_list_days_returns_oldest_first(client: BaseClient, tmp_path: Path) -> None:
    parquet_path = tmp_path / "views.parquet"
    parquet_path.write_bytes(b"views")

    upload_day(client, BUCKET, date(2027, 1, 1), parquet_path)
    upload_day(client, BUCKET, date(2026, 12, 31), parquet_path)

    assert list_days(client, BUCKET) == [date(2026, 12, 31), date(2027, 1, 1)]


def test_uploading_a_day_twice_keeps_only_the_new_file(
    client: BaseClient, tmp_path: Path
) -> None:
    day = date(2026, 12, 24)
    parquet_path = tmp_path / "views.parquet"

    parquet_path.write_bytes(b"old")
    upload_day(client, BUCKET, day, parquet_path)
    parquet_path.write_bytes(b"new")
    upload_day(client, BUCKET, day, parquet_path)

    stored = client.get_object(Bucket=BUCKET, Key=day_key(day))
    assert list_days(client, BUCKET) == [day]
    assert stored["Body"].read() == b"new"
