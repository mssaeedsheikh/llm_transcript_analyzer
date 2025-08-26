from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = ""
    DEBUG: bool = False
    API_PREFIX: str = "/api"
    OPENAI_API_KEY: str = ""
    GOOGLE_APPLICATION_CREDENTIALS:str = ""

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
