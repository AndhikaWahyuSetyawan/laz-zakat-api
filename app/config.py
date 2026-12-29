from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "LAZ Zakat & Infak Integration API"
    app_env: str = "development"
    database_url: str = "sqlite:///./laz_zakat.db"
    ref_prefix: str = "ZKT"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
