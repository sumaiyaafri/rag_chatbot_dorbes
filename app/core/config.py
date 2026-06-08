import ast
import logging
from functools import lru_cache
from typing import List, Union, Literal
from pydantic import Field, SecretStr, field_validator, ValidationInfo, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """
    Application Settings configured via environment variables.
    """
    APP_NAME: str = Field(default="dorbes", description="Name of the application")
    ENVIRONMENT: Literal["development", "production", "testing"] = Field(default="development")
    LOG_LEVEL: Literal["CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG", "NOTSET"] = Field(default="INFO")
    
    CORS_ORIGINS: Union[List[str], str] = Field(default=["*"])
    TRUSTED_HOSTS: Union[List[str], str] = Field(default=["*"])
    
    EXPOSE_DOCS: bool = Field(default=True)
    MONGO_DB_CONNECTION_STRING: SecretStr = Field(default=SecretStr(""))
    DATABASE_NAME: str = Field(default="dorbes")
    APP_VERSION: str = Field(default="1.0.0")
    OPEN_AI_KEY: SecretStr = Field(default=SecretStr(""))

    @field_validator("CORS_ORIGINS", "TRUSTED_HOSTS", mode="before")
    @classmethod
    def assemble_list(cls, v: Union[str, List[str]], info: ValidationInfo) -> Union[List[str], str]:
        if isinstance(v, str):
            if v.startswith("[") and v.endswith("]"):
                try:
                    return ast.literal_eval(v)
                except (ValueError, SyntaxError):
                    pass
            return [i.strip() for i in v.split(",") if i.strip()]
        return v

    @model_validator(mode="after")
    def validate_production_settings(self) -> "Settings":
        if self.ENVIRONMENT == "production":
            if not self.MONGO_DB_CONNECTION_STRING.get_secret_value():
                raise ValueError("MONGO_DB_CONNECTION_STRING must be set in production")
            if self.CORS_ORIGINS == ["*"] or self.CORS_ORIGINS == "*":
                logging.warning("CORS_ORIGINS is set to '*' in production. This is insecure.")
            if self.TRUSTED_HOSTS == ["*"] or self.TRUSTED_HOSTS == "*":
                logging.warning("TRUSTED_HOSTS is set to '*' in production. This is insecure.")
        return self

    @property
    def is_development(self) -> bool:
        return self.ENVIRONMENT == "development"

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=True
    )

@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
