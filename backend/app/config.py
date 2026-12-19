from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
class Settings(BaseSettings):
    database_url: str
    jwt_secret: str = Field(min_length=32)
    model_root: str
    cors_origins: list[str] = []
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')
