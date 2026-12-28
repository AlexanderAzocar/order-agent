from functools import lru_cache

from pydantic import PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # The driver is explicit: a bare postgresql:// makes SQLAlchemy look for
    # psycopg2, which is not installed.
    database_url: PostgresDsn

    # Only turned off in local development, where the site is plain HTTP.
    cookie_secure: bool = True


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]  # read from the environment
