"""S3-compatible object storage abstraction.

Uses boto3 against either real AWS S3 or MinIO in dev. The bucket is
created on first use if it doesn't exist.
"""
from __future__ import annotations

import asyncio
import io
import uuid
from typing import IO

import boto3
from botocore.config import Config as BotoConfig
from botocore.exceptions import ClientError

from toofan_shared.config import get_settings
from toofan_shared.logging import get_logger

log = get_logger(__name__)


class StorageService:
    def __init__(self) -> None:
        s = get_settings()
        self._client = boto3.client(
            "s3",
            endpoint_url=s.s3_endpoint,
            aws_access_key_id=s.s3_access_key,
            aws_secret_access_key=s.s3_secret_key,
            region_name=s.s3_region,
            config=BotoConfig(signature_version="s3v4", retries={"max_attempts": 3}),
        )
        self._bucket = s.s3_bucket

    async def ensure_bucket(self) -> None:
        try:
            await asyncio.to_thread(self._client.head_bucket, Bucket=self._bucket)
        except ClientError:
            await asyncio.to_thread(self._client.create_bucket, Bucket=self._bucket)
            log.info("storage.bucket.created", bucket=self._bucket)

    async def upload(self, key: str, data: bytes, content_type: str = "application/octet-stream") -> str:
        await asyncio.to_thread(
            self._client.put_object,
            Bucket=self._bucket,
            Key=key,
            Body=data,
            ContentType=content_type,
        )
        return f"s3://{self._bucket}/{key}"

    async def upload_image(self, file: IO[bytes], ext: str = ".jpg") -> tuple[str, bytes]:
        data = file.read()
        key = f"images/{uuid.uuid4().hex}{ext}"
        url = await self.upload(key, data, content_type=f"image/{ext.lstrip('.')}")
        return key, data

    async def presigned_url(self, key: str, expires: int = 3600) -> str:
        return await asyncio.to_thread(
            self._client.generate_presigned_url,
            "get_object",
            Params={"Bucket": self._bucket, "Key": key},
            ExpiresIn=expires,
        )


_storage: StorageService | None = None


def get_storage() -> StorageService:
    global _storage
    if _storage is None:
        _storage = StorageService()
    return _storage
