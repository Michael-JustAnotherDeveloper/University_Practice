from types import SimpleNamespace
from unittest.mock import AsyncMock

import aioboto3
import pytest

from repos.blob import S3Client
from config.config import S3Config


class FakeS3ContextClient:
    def __init__(self, url="https://example.com/presigned", error=None):
        self.url = url
        self.error = error
        self.generate_presigned_url = AsyncMock(side_effect=error, return_value=url)
        self.entered = False
        self.exited = False

    async def __aenter__(self):
        self.entered = True
        return self

    async def __aexit__(self, exc_type, exc, tb):
        self.exited = True
        return False


class FakeS3Session:
    def __init__(self, client):
        self._client = client
        self.client_calls = []

    def client(self, service_name, endpoint_url=None):
        self.client_calls.append((service_name, endpoint_url))
        return self._client


def make_cfg(endpoint="https://s3.example.com"):
    return SimpleNamespace(bucket_name="my-bucket", endpoint_url=endpoint)


async def test_generate_presigned_url_success_and_args():
    fake_client = FakeS3ContextClient(url="https://s3.example.com/my-bucket/key?sig=1")
    fake_session = FakeS3Session(fake_client)
    s3c = S3Client(fake_session, make_cfg("https://s3.example.com"))

    url = await s3c.generate_presigned_url("article-key-123")

    assert url == "https://s3.example.com/my-bucket/key?sig=1"
    assert fake_session.client_calls == [("s3", "https://s3.example.com")]
    assert fake_client.entered and fake_client.exited
    fake_client.generate_presigned_url.assert_awaited_once_with(
        ClientMethod="get_object",
        Params={"Bucket": "my-bucket", "Key": "article-key-123"},
        ExpiresIn=3600,
    )


async def test_generate_presigned_url_passes_custom_key_and_bucket():
    fake_client = FakeS3ContextClient(url="https://other")
    s3c = S3Client(FakeS3Session(fake_client), make_cfg())
    await s3c.generate_presigned_url("another/key.html")
    _, kwargs = fake_client.generate_presigned_url.call_args
    assert kwargs["Params"] == {"Bucket": "my-bucket", "Key": "another/key.html"}


async def test_generate_presigned_url_propagates_error_and_closes_client():
    err = RuntimeError("s3 unavailable")
    fake_client = FakeS3ContextClient(error=err)
    s3c = S3Client(FakeS3Session(fake_client), make_cfg())

    with pytest.raises(RuntimeError, match="s3 unavailable"):
        await s3c.generate_presigned_url("key")
    assert fake_client.exited is True


async def test_s3_config_endpoint_url_normalization():
    from dataclasses import replace

    no_scheme = replace(S3Config(), endpoint="s3.local")
    assert no_scheme.endpoint_url == "https://s3.local"

    with_http = replace(S3Config(), endpoint="http://127.0.0.1:9000")
    assert with_http.endpoint_url == "http://127.0.0.1:9000"
    assert S3Config().endpoint_url.startswith(("https://", "http://"))


async def test_generate_presigned_url_with_real_aioboto3_offline():
    cfg = SimpleNamespace(bucket_name="test-bucket", endpoint_url="https://s3.example.com")
    session = aioboto3.Session(
        aws_access_key_id="test-access-key",
        aws_secret_access_key="test-secret-key",
        region_name="us-east-1",
    )
    s3c = S3Client(session, cfg)
    url = await s3c.generate_presigned_url("doc-key")
    assert "test-bucket" in url
    assert "doc-key" in url
    assert "Expires=" in url
