from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    database_url: str
    storage_dir: str = "../storage/uploads"
    max_upload_size_mb: int = 10

    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    storage_backend: str = "local"

    s3_bucket_name: str | None = None
    s3_region: str = "ap-south-1"
    s3_endpoint_url: str | None = None

    aws_access_key_id: str | None = None
    aws_secret_access_key: str | None = None


settings = Settings()