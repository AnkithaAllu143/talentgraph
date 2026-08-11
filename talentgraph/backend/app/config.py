"""
Configuration loaded exclusively from environment variables.
Never hardcode CognoDB credentials here or anywhere else in the codebase.
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    BOLT_URI: str = os.environ.get("BOLT_URI", "")
    BOLT_USER: str = os.environ.get("BOLT_USER", "cognodb")
    BOLT_PASSWORD: str = os.environ.get("BOLT_PASSWORD", "")
    DATABASE_NAME: str = os.environ.get("DATABASE_NAME", "neo4j")
    CORS_ORIGINS: list[str] = os.environ.get("CORS_ORIGINS", "http://localhost:5173").split(",")

    def validate(self) -> list[str]:
        missing = []
        if not self.BOLT_URI:
            missing.append("BOLT_URI")
        if not self.BOLT_PASSWORD:
            missing.append("BOLT_PASSWORD")
        return missing


settings = Settings()
