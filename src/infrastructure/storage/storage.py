import asyncio
import boto3
from botocore.config import Config
from uuid import uuid4
from application.ports.storage_port import StoragePort


class S3StorageAdapter(StoragePort):

    def __init__(
        self,
        bucket: str,
        endpoint_url: str | None = None,
        access_key: str = "",
        secret_key: str = "",

    ):
        self.bucket = bucket
        self.endpoint_url = endpoint_url
        self.client = boto3.client(
            "s3",
            endpoint_url=endpoint_url,
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            region_name=region,
            config=Config(signature_version="s3v4"),
        )

    async def upload(
        self,
        data: bytes,
        filename: str,
        mime_type: str,
    ) -> str:
        key = f"tracks/{uuid4()}/{filename}"
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            lambda: self.client.put_object(
                Bucket=self.bucket,
                Key=key,
                Body=data,
                ContentType=mime_type,
            ),
        )
        return f"s3://{self.bucket}/{key}"

    async def upload_image(
        self,
        data: bytes,
        filename: str,
        mime_type: str,
    ) -> str:
        key = f"covers/{uuid4()}/{filename}"
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            lambda: self.client.put_object(
                Bucket=self.bucket,
                Key=key,
                Body=data,
                ContentType=mime_type,
            ),
        )
        return f"{self.endpoint_url}/{self.bucket}/{key}"

    async def get_stream_url(
        self,
        file_url: str,
        expires_seconds: int = 3600,
    ) -> str:
        key = file_url.replace(f"s3://{self.bucket}/", "")
        loop = asyncio.get_event_loop()
        url = await loop.run_in_executor(
            None,
            lambda: self.client.generate_presigned_url(
                "get_object",
                Params={"Bucket": self.bucket, "Key": key},
                ExpiresIn=expires_seconds,
            ),
        )
        return url