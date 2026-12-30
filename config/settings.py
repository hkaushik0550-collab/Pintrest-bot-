
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env", override=False)


def env_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)

    if value is None:
        return default

    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass
class Settings:
    root_dir: Path
    storage_dir: Path

    gemini_api_key: str | None
    text_model: str
    image_model: str

    daily_pin_count: int
    categories: tuple[str, ...]

    pinterest_publishing_enabled: bool
    pinterest_access_token: str | None
    pinterest_board_id: str | None

    affiliate_enabled: bool

    @classmethod
    def from_env(cls):
        storage = ROOT_DIR / "storage"

        return cls(
            root_dir=ROOT_DIR,
            storage_dir=storage,

            gemini_api_key=os.getenv("GEMINI_API_KEY"),
            text_model=os.getenv(
                "GEMINI_TEXT_MODEL",
                "gemini-2.5-flash"
            ),
            image_model=os.getenv(
                "GEMINI_IMAGE_MODEL",
                "gemini-3.1-flash-lite-image"
            ),

            daily_pin_count=max(
                1,
                int(os.getenv("DAILY_PIN_COUNT", "5"))
            ),

            categories=(
                "home decor",
                "smart gadgets",
                "kitchen finds",
                "lifestyle products",
                "unusual and interesting finds",
            ),

            pinterest_publishing_enabled=env_bool(
                "PINTEREST_PUBLISHING_ENABLED",
                False
            ),

            pinterest_access_token=os.getenv(
                "PINTEREST_ACCESS_TOKEN"
            ),

            pinterest_board_id=os.getenv(
                "PINTEREST_BOARD_ID"
            ),

            affiliate_enabled=env_bool(
                "AFFILIATE_ENABLED",
                False
            ),
        )

    def ensure_storage_dirs(self):
        folders = [
            self.storage_dir / "ideas",
            self.storage_dir / "generated_pins",
            self.storage_dir / "scheduled",
            self.storage_dir / "published",
            self.storage_dir / "analytics",
            self.storage_dir / "logs",
        ]

        for folder in folders:
            folder.mkdir(parents=True, exist_ok=True)

    def validate_generation(self):
        if not self.gemini_api_key:
            raise RuntimeError(
                "GEMINI_API_KEY is missing. "
                "Add it to your environment or GitHub Secrets."
            )

    def validate_publishing(self):
        if not self.pinterest_publishing_enabled:
            raise RuntimeError(
                "Pinterest publishing is disabled."
            )

        if not self.pinterest_access_token:
            raise RuntimeError(
                "PINTEREST_ACCESS_TOKEN is missing."
            )

        if not self.pinterest_board_id:
            raise RuntimeError(
                "PINTEREST_BOARD_ID is missing."
            )


settings = Settings.from_env()
