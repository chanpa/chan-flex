from pathlib import Path

import dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

dotenv.load_dotenv(Path(__file__).parent / ".env")


class Settings(BaseSettings):
    app_name: str = "Chan Flex"
    admin_email: str
    items_per_user: int = 50

    model_config = SettingsConfigDict(env_file=".env")
