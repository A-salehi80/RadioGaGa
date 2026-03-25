import os
from dataclasses import dataclass

from dacite import from_dict
from environs import Env

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
ENV_PATH = os.path.join(BASE_DIR, ".env")


@dataclass(frozen=True)
class RedisConfig:
    server: str
    password: str
    port: int = 6379
    db: int = 7
    ttl: int = 3600 * 24

    @property
    def url(self) -> str:
        return f"redis://:{self.password}@{self.server}:{self.port}/{self.db}"


@dataclass(frozen=True)
class DatabaseConfig:
    host: str
    port: int
    user: str
    password: str
    name: str
    echo: bool = False
    @property
    def url(self) -> str:
        return f"postgresql+asyncpg://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"


@dataclass(frozen=True, slots=True)
class StorageConfig:
    bucket: str
    endpoint_url: str | None = None
    access_key: str = ""
    secret_key: str = ""
    region: str = "us-east-1"


@dataclass(frozen=True, slots=True)
class CacheConfig:
    enabled: bool = True
    ttl_pending: int = 600
    ttl_active: int = 3600
    sync_workers: int = 3
    max_retries: int = 3
    circuit_breaker_threshold: int = 5


@dataclass(frozen=True, slots=True)
class IcecastConfig:
    host: str = "localhost"
    port: int = 8080
    source_password: str = "radiogaga_source"
    mount: str = "/stream"

    def source_url(self) -> str:
        return f"icecast://source:{self.source_password}@{self.host}:{self.port}{self.mount}"


@dataclass(frozen=True, slots=True)
class Settings:
    redis: RedisConfig
    db: DatabaseConfig
    cache: CacheConfig
    storage: StorageConfig
    icecast: IcecastConfig


env = Env()
env.read_env(path=ENV_PATH, override=True)

settings = from_dict(
    data_class=Settings,
    data={
        "redis": {
            "server": env.str("REDIS_SERVER"),
            "password": env.str("REDIS_PASSWORD"),
            "port": env.int("REDIS_PORT", 6379),
            "db": env.int("REDIS_DB", 6),
            "ttl": env.int("REDIS_TTL", 3600 * 24),
        },
        "db": {
            "host": env.str("DATABASE_HOST"),
            "port": env.int("DATABASE_PORT"),
            "user": env.str("DATABASE_USER"),
            "password": env.str("DATABASE_PASSWORD"),
            "name": env.str("DATABASE_NAME"),
            "echo": env.bool("DB_ECHO", False),
        },
        "cache": {
            "enabled": env.bool("CACHE_ENABLED", True),
            "ttl_pending": env.int("CACHE_TTL_PENDING", 600),
            "ttl_active": env.int("CACHE_TTL_ACTIVE", 3600),
            "sync_workers": env.int("CACHE_SYNC_WORKERS", 3),
            "max_retries": env.int("CACHE_MAX_RETRIES", 3),
            "circuit_breaker_threshold": env.int("CACHE_CIRCUIT_BREAKER_THRESHOLD", 5),
        },
        "storage": {
            "bucket": env.str("S3_BUCKET"),
            "endpoint_url": env.str("S3_ENDPOINT_URL", None),
            "access_key": env.str("S3_ACCESS_KEY", ""),
            "secret_key": env.str("S3_SECRET_KEY", ""),
            "region": env.str("S3_REGION", "us-east-1"),
        },
        "icecast": {
            "host": env.str("ICECAST_HOST", "localhost"),
            "port": env.int("ICECAST_PORT", 8080),
            "source_password": env.str("ICECAST_SOURCE_PASSWORD", "radiogaga_source"),
            "mount": env.str("ICECAST_MOUNT", "/stream"),
        },
    },
)
