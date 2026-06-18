# rate-radar

Async Telegram bot: CBR exchange rates, crypto prices (CoinGecko), inline menu, `/convert`.

## Run

```bash
cp .env.example .env   # BOT_TOKEN=...
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m bot.main
```

## Commands

| Command | Behavior |
|---------|----------|
| `/rates` | CBR + crypto snapshot |
| `/convert 100 usd rub` | currency conversion |
| `/usd`, `/eur`, `/btc` | quick quote |

## Stack

aiogram 3 · asyncio · SQLite event log

Events (`user_start`, `feature_use`, `error`) are stored locally for basic usage analytics.
