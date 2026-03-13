from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str
    ECHO_SQL: bool = False  # 生产环境应为 False
    SECRET_KEY: str  # 必须通过环境变量设置，无默认值
    OPENAI_API_KEY: str | None = None
    OPENAI_BASE_URL: str | None = None
    OPENAI_MODEL: str = ""

    # Embedding Settings (defaults to OpenAI if not set)
    EMBEDDING_API_KEY: str | None = None
    EMBEDDING_BASE_URL: str | None = None
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"  # Keep for backward compatibility or as default
    EMBEDDING_MODEL: str | None = None  # specific embedding model override

    # AI Provider Settings
    AI_PROVIDER: str = "openai"  # openai | gemini
    GEMINI_API_KEY: str | None = None
    GEMINI_MODEL: str = "gemini-2.0-flash"

    # 数据库连接池配置
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20
    DB_POOL_TIMEOUT: int = 30

    # SMTP Settings
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str | None = None
    SMTP_PASSWORD: str | None = None
    SMTP_FROM_EMAIL: str | None = None
    SMTP_TLS: bool = True

    # File Upload Settings
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_SIZE_MB: int = 10

    # 环境配置
    ENVIRONMENT: str = "development"  # development | production

    # Prompt Metrics 设置
    METRICS_ENABLED: bool = True
    METRICS_FLUSH_INTERVAL_S: float = 30.0  # 缓冲区刷写间隔（秒）
    METRICS_BUFFER_SIZE: int = 10_000  # 内存缓冲区最大条数
    METRICS_BATCH_INSERT_SIZE: int = 500  # 单次批量写入上限

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


# mypy doesn't recognize pydantic-settings reads from env vars at runtime
settings = Settings()  # type: ignore[call-arg]
