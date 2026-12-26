from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "DataVault API"
    ENV: str = "development"
    SECRET_KEY: str = "change-me-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    SNOWFLAKE_ACCOUNT: str
    SNOWFLAKE_USER: str
    SNOWFLAKE_PASSWORD: str
    SNOWFLAKE_WAREHOUSE: str = "COMPUTE_WH"
    SNOWFLAKE_DATABASE: str = "BANKING_DW"
    SNOWFLAKE_SCHEMA: str = "GOLD"
    SNOWFLAKE_ROLE: str = "ACCOUNTADMIN"

    AWS_REGION: str = "ap-south-1"
    S3_BUCKET_NAME: str = "banking-data-platform"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
