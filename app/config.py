from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    app_name: str = Field(default="Finance API")
    debug: bool = Field(default=False)

    database_url: str = Field(default="sqlite+aiosqlite:///./app.db")

    jwt_secret_key: str = Field(default="CHANGE_ME_DEV_SECRET")
    jwt_algorithm: str = Field(default="HS256")
    access_token_expires_minutes: int = Field(default=60 * 8)

    service_base_url: str = Field(default="http://localhost:9001")
    service_timeout_seconds: float = Field(default=10.0)

    # Pydantic v2 uses model_config above


settings = Settings()


