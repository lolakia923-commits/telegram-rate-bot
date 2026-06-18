# Rate Radar — Telegram-бот курсов валют

Telegram-бот на **aiogram 3**: курсы ЦБ РФ, криптовалюты, конвертер.

## Функции

- `/rates` — все курсы
- `/convert 100 usd rub` — конвертация
- Inline-меню с кнопками
- Асинхронные запросы к API (ЦБ, CoinGecko)

## Запуск

```bash
cp .env.example .env   # BOT_TOKEN=...
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m bot.main
```

## Стек

Python 3 · aiogram 3 · asyncio · SQLite (аналитика)

## Автор

[Nikita Sokolov](https://github.com/lolakia923-commits) · [Kwork](https://kwork.ru/user/nikitasokolov44)
