from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str
    jwt_secret: str
    handoff_secret: str
    google_maps_api_key: str = ""
    gemini_api_key: str = ""
    gemini_model: str = ""


settings = Settings()
