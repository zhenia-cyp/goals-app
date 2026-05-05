from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    This class defines the application settings
    and loads them from the environment"""
    HOST: str
    PORT: int = 8000
    DEBUG: bool = True
    RELOAD: bool = True

    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str
    POSTGRES_HOST: str
    POSTGRES_PORT: int

    REDIS_PORT: str
    DATABASE_URL: str
    REDIS_URL: str

    ALGORITHM: str
    JWT_SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int
    REFRESH_TOKEN_EXPIRE_MINUTES: int
    RESET_PASSWORD_TOKEN_EXPIRE_MINUTES: int
    EMAIL_VERIFICATION_TOKEN_EXPIRE_MINUTES: int
    RESET_URL: str
    EMAIL_VERIFICATION_URL: str
    TOKEN_KEY: str
    OPENAI_API_KEY: str
    SMTP_HOST: str
    SMTP_PORT: str
    SMTP_USER: str
    SMTP_PASSWORD: str
    SMTP_USE_TLS: bool

    GOOGLE_CLIENT_ID: str
    GOOGLE_CLIENT_SECRET: str
    GOOGLE_AUTH_PASSWORD: str

    SESSION_SECRET_KEY: str



    @property
    def DATABASE_URL(self) -> str:
        """returns the database connection URL using the defined postgresql settings"""
        return "postgresql+psycopg2://" \
               f"{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@" \
               f"{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/" \
               f"{self.POSTGRES_DB}"

    @property
    def REDIS_URL(self) -> str:
        return f"redis://{self.HOST}:{self.REDIS_PORT}"


    class Config:
        """this class defines environment file settings"""
        # pylint: disable=R0903
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
