from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Snowflake
    SNOWFLAKE_USER: str
    SNOWFLAKE_PASSWORD: str
    SNOWFLAKE_ACCOUNT: str
    SNOWFLAKE_WAREHOUSE: str
    SNOWFLAKE_DATABASE: str
    SNOWFLAKE_SCHEMA: str
    SNOWFLAKE_ROLE: str = "SYSADMIN"

    # OpenAI
    OPENAI_API_KEY: str

    # Qdrant
    QDRANT_URL: str
    QDRANT_API_KEY: str | None = None

    # HubSpot
    HUBSPOT_ACCESS_TOKEN: str | None = None

    # SMTP fallback
    SMTP_HOST: str | None = None
    SMTP_PORT: int = 587
    SMTP_USER: str | None = None
    SMTP_PASS: str | None = None
    FROM_EMAIL: str | None = None

    # Gmail IMAP (new)
    EMAIL: str  # Gmail address
    APP_PW: str  # Gmail App Password
    IMAP_HOST: str = "imap.gmail.com"
    IMAP_PORT: int = 993

    class Config:
        env_file = ".env"


settings = Settings()
