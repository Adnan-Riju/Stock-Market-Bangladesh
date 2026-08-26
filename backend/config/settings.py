# pyright: reportMissingImports=false, reportMissingModuleSource=false
import os
from typing import Optional

try:
    from pydantic_settings import BaseSettings, SettingsConfigDict
    class Settings(BaseSettings):
        model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="allow")
        
        PROJECT_NAME: str = "Bangladesh Stock Market Multi-Agent AI System"
        API_V1_STR: str = "/api/v1"
        
        # DSE / Data URLs
        DSE_URL: str = "https://www.dsebd.org"
        DSE_LATEST_SHARE_PRICE_URL: str = "https://www.dsebd.org/latest_share_price_scroll_l.php"
        
        # LLM Settings
        GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
        DEFAULT_MODEL: str = "gemini-1.5-flash"
        
        # Storage
        DATA_DIR: str = os.getenv("DATA_DIR", "data")
except ImportError:
    try:
        from pydantic import BaseSettings
        class Settings(BaseSettings):
            PROJECT_NAME: str = "Bangladesh Stock Market Multi-Agent AI System"
            API_V1_STR: str = "/api/v1"
            DSE_URL: str = "https://www.dsebd.org"
            DSE_LATEST_SHARE_PRICE_URL: str = "https://www.dsebd.org/latest_share_price_scroll_l.php"
            GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
            DEFAULT_MODEL: str = "gemini-1.5-flash"
            DATA_DIR: str = os.getenv("DATA_DIR", "data")

            class Config:
                env_file = ".env"
                extra = "allow"
    except ImportError:
        class Settings:
            PROJECT_NAME: str = "Bangladesh Stock Market Multi-Agent AI System"
            API_V1_STR: str = "/api/v1"
            DSE_URL: str = "https://www.dsebd.org"
            DSE_LATEST_SHARE_PRICE_URL: str = "https://www.dsebd.org/latest_share_price_scroll_l.php"
            GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
            DEFAULT_MODEL: str = "gemini-1.5-flash"
            DATA_DIR: str = os.getenv("DATA_DIR", "data")

settings = Settings()
