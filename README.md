# Rate Radar — Telegram-бот курсов валют

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![aiogram](https://img.shields.io/badge/aiogram-3.x-26A5E4?style=flat-square)](https://docs.aiogram.dev/)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)
[![Kwork](https://img.shields.io/badge/Kwork-Заказать-00a046?style=flat-square)](https://kwork.ru/user/nikitasokolov44)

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
