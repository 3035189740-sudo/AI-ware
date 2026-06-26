from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    app_name: str = "Smart Warehouse AI Agent"
    version: str = "1.0.0"
    environment: str = os.getenv("APP_ENV", "local")
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./data/warehouse.db")
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY")
    mysql_host: str = os.getenv("MYSQL_HOST", "localhost")
    mysql_port: int = int(os.getenv("MYSQL_PORT", "3306"))
    redis_host: str = os.getenv("REDIS_HOST", "localhost")
    milvus_host: str = os.getenv("MILVUS_HOST", "localhost")


settings = Settings()
