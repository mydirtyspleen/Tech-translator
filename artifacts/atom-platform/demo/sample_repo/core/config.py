from pydantic import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "SampleApp"
    DATABASE_URL: str = "postgresql://localhost/sampledb"
    DEBUG: bool = False
    SECRET_KEY: str = "dev-secret-change-in-prod"

    class Config:
        env_file = ".env"

settings = Settings()
