from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DOUBAO_API_KEY: str = ""
    DOUBAO_API_BASE_URL: str = "https://api.doubao.com"

    DEEPSEEK_API_KEY: str = ""
    DEEPSEEK_API_BASE_URL: str = "https://api.deepseek.com"

    GATEWAY_HOST: str = "0.0.0.0"
    GATEWAY_PORT: int = 8000

    DATABASE_URL: str = "sqlite+aiosqlite:///./llm_gateway.db"

    SECRET_KEY: str = "llm_gateway_secret_key_2024"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"


settings = Settings()
