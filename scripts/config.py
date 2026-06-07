from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Settings:
    firebase_project_id: str
    firebase_credentials: Path
    environment: str
    reports_dir: Path
    seed_data_dir: Path
    sample_size: int
    log_level: str

    @staticmethod
    def from_env() -> "Settings":
        load_dotenv(ROOT_DIR / ".env", override=False)

        credentials = Path(
            os.getenv("FIREBASE_CREDENTIALS", "serviceAccountKey.json")
        )
        if not credentials.is_absolute():
            credentials = ROOT_DIR / credentials

        return Settings(
            firebase_project_id=os.getenv("FIREBASE_PROJECT_ID", "bahy-efrei").strip(),
            firebase_credentials=credentials,
            environment=os.getenv("ENVIRONMENT", "development").strip(),
            reports_dir=ROOT_DIR / os.getenv("REPORTS_DIR", "reports").strip(),
            seed_data_dir=ROOT_DIR / os.getenv("SEED_DATA_DIR", "data/seed").strip(),
            sample_size=int(os.getenv("SAMPLE_SIZE", "100")),
            log_level=os.getenv("LOG_LEVEL", "INFO").strip().upper(),
        )
