from abc import ABC, abstractmethod


# application/ports/storage_port.py
from abc import ABC, abstractmethod


class StoragePort(ABC):

    @abstractmethod
    async def upload(
        self,
        data: bytes,
        filename: str,
        mime_type: str,
    ) -> str: ...

    @abstractmethod
    async def upload_image(
        self,
        data: bytes,
        filename: str,
        mime_type: str,
    ) -> str: ...      # returns cover image URL

    @abstractmethod
    async def get_stream_url(
        self,
        file_url: str,
        expires_seconds: int = 3600,
    ) -> str: ...