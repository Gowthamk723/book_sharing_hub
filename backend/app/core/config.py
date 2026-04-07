from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    mongodb_uri: str = "mongodb://localhost:27017/batch1_prj" # default fallback
    jwt_secret: str = "super-secret-key"
    cloudinary_url: str = ""
    port: int = 8000
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24 * 7 # 7 days

    class Config:
        env_file = ".env"

settings = Settings()
