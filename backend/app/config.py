from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Healthcare Modernization API"
    app_version: str = "1.0.0"
    database_url: str = "postgresql://healthcare:healthcare@db:5432/healthcare"
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    # Database connection pool settings
    db_pool_size: int = 5
    db_max_overflow: int = 10
    db_pool_pre_ping: bool = True
    db_pool_recycle: int = 1800  # 30 minutes

    model_config = {"env_prefix": "HEALTHCARE_"}


settings = Settings()
