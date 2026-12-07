from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "FreshCart API"
    SECRET_KEY: str = "dev-only-change-in-production-32bytes-min-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    model_config = SettingsConfigDict(env_prefix="FRESHCART_", extra="ignore")


settings = Settings()
