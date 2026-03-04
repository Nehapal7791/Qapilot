from functools import lru_cache
from pathlib import Path
from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

 
env_path = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(env_path)


class Settings(BaseSettings):
    """
    Central typed configuration.
    Reads from environment variables (.env is loaded above).
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # AWS
    aws_access_key_id: str = Field(..., alias="AWS_ACCESS_KEY_ID")
    aws_secret_access_key: str = Field(..., alias="AWS_SECRET_ACCESS_KEY")
    aws_default_region: str = Field("us-east-1", alias="AWS_DEFAULT_REGION")

    # Nova Models
    nova_pro_model: str = Field(..., alias="NOVA_PRO_MODEL")
    nova_lite_model: str = Field(..., alias="NOVA_LITE_MODEL")
    nova_micro_model: str = Field(..., alias="NOVA_MICRO_MODEL")

    # App Config
    qapilot_max_steps: int = Field(20, alias="QAPILOT_MAX_STEPS")
    qapilot_headless: bool = Field(True, alias="QAPILOT_HEADLESS")


@lru_cache
def get_settings() -> Settings:
    return Settings()


# Global config object (import everywhere)
cfg = get_settings()