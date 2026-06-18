import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BOT_ID = "rate-radar"
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DB_PATH = DATA_DIR / f"{BOT_ID}.db"


@dataclass(frozen=True)
class Config:
    token: str
    affiliate_bybit: str
    affiliate_binance: str


def load_config() -> Config:
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("BOT_TOKEN не задан. Скопируй .env.example → .env")
    return Config(
        token=token,
        affiliate_bybit=os.getenv("AFFILIATE_BYBIT_URL", "").strip(),
        affiliate_binance=os.getenv("AFFILIATE_BINANCE_URL", "").strip(),
    )
