from functools import lru_cache

from pydantic import PostgresDsn, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # The driver is explicit: a bare postgresql:// makes SQLAlchemy look for
    # psycopg2, which is not installed.
    database_url: PostgresDsn

    # Where people open the site. Only sessions started there count, and invitations
    # link to it.
    web_url: str

    clerk_secret_key: SecretStr
    # Optional. With it, sessions are checked without asking Clerk for its keys.
    clerk_jwt_key: str | None = None
    # Optional. Without it, we do not hear when someone changes their account.
    clerk_webhook_signing_secret: SecretStr = SecretStr("")


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]  # read from the environment
