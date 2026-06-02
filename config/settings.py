from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    """
    Core configuration settings loaded from environment variables.
    """
    # Use pydantic-settings ConfigDict to load from .env by default
    model_config = SettingsConfigDict(
        env_file=".env", 
        env_file_encoding="utf-8", 
        extra="ignore"
    )

    NETBIRD_BASE_URL: str = Field(default="https://api.netbird.io")
    NETBIRD_API_TOKEN: str = Field(default="")
    TIMEOUT: int = Field(default=10)

# Instantiate a singleton to be imported across the framework
settings = Settings()
