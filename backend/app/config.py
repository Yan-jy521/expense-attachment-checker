from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "mysql+pymysql://app:app@127.0.0.1:3308/expense?charset=utf8mb4"
    secret_key: str = "dev-secret-change-me"
    upload_dir: str = "data/uploads"
    timezone: str = "Asia/Shanghai"
    session_ttl_hours: int = 12

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
