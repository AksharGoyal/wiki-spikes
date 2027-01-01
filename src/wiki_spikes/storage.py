"""Save each day's Parquet file to a storage bucket, and list the days already there."""

import argparse
import os
from datetime import date
from pathlib import Path

import boto3
from botocore.client import BaseClient

PREFIX = "daily_views/"


def make_client() -> BaseClient:
    """Return a client for the R2 account at R2_ENDPOINT.

    Preconditions:
    - R2_ENDPOINT, AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY are set
    """
    return boto3.client(
        "s3", endpoint_url=os.environ["R2_ENDPOINT"], region_name="auto"
    )


def day_key(day: date) -> str:
    """Return the name that day's file has in the bucket.

    >>> day_key(date(2026, 12, 24))
    'daily_views/2026-12-24.parquet'
    """
    return f"{PREFIX}{day}.parquet"


def upload_day(client: BaseClient, bucket: str, day: date, parquet_path: Path) -> None:
    """Save parquet_path as that day's file, replacing any earlier one."""
    client.upload_file(Filename=str(parquet_path), Bucket=bucket, Key=day_key(day))


def list_days(client: BaseClient, bucket: str) -> list[date]:
    """Return the days that have a file in the bucket, oldest first."""
    pages = client.get_paginator("list_objects_v2").paginate(
        Bucket=bucket, Prefix=PREFIX
    )
    keys = [item["Key"] for page in pages for item in page.get("Contents", [])]
    return sorted(date.fromisoformat(Path(key).stem) for key in keys)


def main() -> None:
    """Upload the day given on the command line, then print how many are stored."""
    parser = argparse.ArgumentParser(description="Upload one cleaned day.")
    parser.add_argument(
        "day", type=date.fromisoformat, help="day to upload, as YYYY-MM-DD"
    )
    args = parser.parse_args()

    parquet_path = Path("data") / f"views-{args.day}.parquet"
    bucket = os.environ["R2_BUCKET"]

    client = make_client()
    upload_day(client, bucket, args.day, parquet_path)
    print(f"Uploaded {args.day}; {len(list_days(client, bucket)):,} days stored")


if __name__ == "__main__":
    main()
