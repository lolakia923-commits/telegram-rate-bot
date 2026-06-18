from __future__ import annotations

from aiogram import Dispatcher, F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from bot.config import BOT_ID, DB_PATH, load_config
from bot.rates import build_rate_report, convert
from bot.analytics import Analytics

router = Router()
analytics = Analytics(DB_PATH, BOT_ID)


def affiliate_keyboard() -> InlineKeyboardMarkup | None:
    cfg = load_config()
    buttons = []
    if cfg.affiliate_bybit:
        buttons.append(
            [InlineKeyboardButton(text="📈 Bybit", url=cfg.affiliate_bybit)]
        )
    if cfg.affiliate_binance:
        buttons.append(
            [InlineKeyboardButton(text="🟡 Binance", url=cfg.affiliate_binance)]
        )
    if not buttons:
        return None
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📊 Все курсы", callback_data="rates")],
            [
                InlineKeyboardButton(text="💵 USD", callback_data="fiat:USD"),
                InlineKeyboardButton(text="💶 EUR", callback_data="fiat:EUR"),
            ],
            [
                InlineKeyboardButton(text="₿ BTC", callback_data="crypto:BTC"),
                InlineKeyboardButton(text="Ξ ETH", callback_data="crypto:ETH"),
            ],
            [InlineKeyboardButton(text="🔄 Конвертер", callback_data="help:convert")],
        ]
    )


@router.message(Command("start"))
async def cmd_start(message: Message) -> None:
    uid = message.from_user.id if message.from_user else None
    analytics.track("user_start", user_id=uid)
    await message.answer(
        "👋 <b>Rate Radar</b> — курсы валют ЦБ и крипты в одном месте.\n\n"
        "Выбери действие или напиши:\n"
        "<code>/convert 100 usd rub</code>",
        reply_markup=main_menu(),
    )


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(
        "<b>Команды</b>\n"
        "/start — меню\n"
        "/rates — все курсы\n"
        "/convert 100 usd rub — конвертация\n"
        "/usd /eur /btc — быстрый курс",
    )


@router.message(Command("rates"))
async def cmd_rates(message: Message) -> None:
    uid = message.from_user.id if message.from_user else None
    try:
        text = await build_rate_report()
        analytics.track("feature_use", user_id=uid, meta={"action": "rates"})
        kb = affiliate_keyboard()
        if kb:
            analytics.track("affiliate_impression", user_id=uid, meta={"placement": "rates"})
        await message.answer(text, reply_markup=kb)
    except Exception as exc:
        analytics.track("error", user_id=uid, meta={"error": str(exc)})
        await message.answer("⚠️ Не удалось загрузить курсы. Попробуй позже.")


@router.message(Command("convert"))
async def cmd_convert(message: Message, command: CommandObject) -> None:
    uid = message.from_user.id if message.from_user else None
    args = (command.args or "").split()
    if len(args) != 3:
        await message.answer("Формат: <code>/convert 100 usd rub</code>")
        return
    try:
        amount = float(args[0].replace(",", "."))
    except ValueError:
        await message.answer("Сумма должна быть числом.")
        return
    src, dst = args[1], args[2]
    try:
        result = await convert(amount, src, dst)
        if not result:
            await message.answer("Не знаю такую пару. Пример: usd, eur, rub, btc, eth")
            return
        analytics.track("feature_use", user_id=uid, meta={"action": "convert", "pair": f"{src}_{dst}"})
        kb = affiliate_keyboard()
        if kb:
            analytics.track("affiliate_impression", user_id=uid, meta={"placement": "convert"})
        await message.answer(result + "\n\n💡 Купить крипту:", reply_markup=kb)
    except Exception as exc:
        analytics.track("error", user_id=uid, meta={"error": str(exc)})
        await message.answer("⚠️ Ошибка конвертации.")


@router.callback_query(F.data == "rates")
async def cb_rates(query: CallbackQuery) -> None:
    uid = query.from_user.id
    try:
        text = await build_rate_report()
        analytics.track("feature_use", user_id=uid, meta={"action": "rates"})
        kb = affiliate_keyboard()
        if kb:
            analytics.track("affiliate_impression", user_id=uid, meta={"placement": "rates"})
        await query.message.edit_text(text, reply_markup=kb)
    except Exception as exc:
        analytics.track("error", user_id=uid, meta={"error": str(exc)})
        await query.answer("Ошибка загрузки", show_alert=True)
    await query.answer()


@router.callback_query(F.data == "help:convert")
async def cb_help_convert(query: CallbackQuery) -> None:
    await query.message.answer("Напиши: <code>/convert 100 usd rub</code>")
    await query.answer()


@router.callback_query(F.data.startswith("affiliate:"))
async def cb_affiliate_click(query: CallbackQuery) -> None:
    offer = query.data.split(":", 1)[1]
    analytics.track(
        "affiliate_click",
        user_id=query.from_user.id,
        meta={"offer": offer},
    )
    await query.answer()


def setup_routers(dp: Dispatcher) -> None:
    dp.include_router(router)
