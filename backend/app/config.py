
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    DATABASE_URL: str
    ECHO_SQL: bool = False  # 生产环境应为 False
    SECRET_KEY: str  # 必须通过环境变量设置，无默认值
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_BASE_URL: Optional[str] = None
    OPENAI_MODEL: str = ""
    
    # Embedding Settings (defaults to OpenAI if not set)
    EMBEDDING_API_KEY: Optional[str] = None
    EMBEDDING_BASE_URL: Optional[str] = None
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small" # Keep for backward compatibility or as default
    EMBEDDING_MODEL: Optional[str] = None # specific embedding model override

    # AI Provider Settings
    AI_PROVIDER: str = "openai"  # openai | gemini
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL: str = "gemini-2.0-flash"
    
    # 数据库连接池配置
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20
    DB_POOL_TIMEOUT: int = 30
    
    # SMTP Settings
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_FROM_EMAIL: Optional[str] = None
    SMTP_TLS: bool = True
    
    # 环境配置
    ENVIRONMENT: str = "development"  # development | production

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()

