
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL


class Settings:
    pass


class Settings(BaseSettings):
    APP_NAME: str = "RepoPilot AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # PostgreSQL Configuration
    POSTGRES_USER: str = "repopilot"
    POSTGRES_PASSWORD: str
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "repopilot"

    # JWT Authentication
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Redis Configuration
    REDIS_URL: str = "redis://localhost:6379"

    # GitHub OAuth Configuration
    GITHUB_CLIENT_ID: str = ""
    GITHUB_CLIENT_SECRET: str = ""
    GITHUB_REDIRECT_URI: str = (
        "http://localhost:8000/auth/github/callback"
    )

    # GitHub Token Encryption
    GITHUB_TOKEN_ENCRYPTION_KEY: str

    @property
    def DATABASE_URL(self) -> str:
        database_url = URL.create(
            drivername="postgresql+psycopg",
            username=self.POSTGRES_USER,
            password=self.POSTGRES_PASSWORD,
            host=self.POSTGRES_HOST,
            port=self.POSTGRES_PORT,
            database=self.POSTGRES_DB,
        )

        return database_url.render_as_string(
            hide_password=False
        )

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()
  