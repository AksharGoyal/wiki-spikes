from collections.abc import Iterator

import boto3
import pytest
from botocore.client import BaseClient
from moto import mock_aws


@pytest.fixture
def client() -> Iterator[BaseClient]:
    """Give each test its own in-memory S3."""
    with mock_aws():
        yield boto3.client("s3", region_name="us-east-1")


@pytest.fixture
def bucket(client: BaseClient) -> str:
    """Create an empty bucket and return its name."""
    name = "test-bucket"
    client.create_bucket(Bucket=name)
    return name
