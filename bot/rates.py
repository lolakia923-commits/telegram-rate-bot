"""Fetch fiat (CBR) and crypto rates."""

from __future__ import annotations

import aiohttp

CBR_URL = "https://www.cbr-xml-daily.ru/daily_json.js"
COINGECKO_URL = (
    "https://api.coingecko.com/api/v3/simple/price"
    "?ids=bitcoin,ethereum,tether&vs_currencies=usd,rub"
)

FIAT_LABELS = {
    "USD": "🇺🇸 USD",
    "EUR": "🇪🇺 EUR",
    "CNY": "🇨🇳 CNY",
    "GBP": "🇬🇧 GBP",
    "TRY": "🇹🇷 TRY",
}


async def fetch_fiat_rates() -> dict[str, float]:
    async with aiohttp.ClientSession() as session:
        async with session.get(CBR_URL, timeout=aiohttp.ClientTimeout(total=10)) as resp:
            resp.raise_for_status()
            data = await resp.json(content_type=None)
    valutes = data.get("Valute", {})
    rates: dict[str, float] = {"RUB": 1.0}
    for code, item in valutes.items():
        # CBR: Nominal units per Value RUB
        nominal = float(item.get("Nominal", 1))
        value = float(item["Value"])
        rates[code] = value / nominal
    return rates


async def fetch_crypto_usd() -> dict[str, float]:
    async with aiohttp.ClientSession() as session:
        async with session.get(COINGECKO_URL, timeout=aiohttp.ClientTimeout(total=10)) as resp:
            resp.raise_for_status()
            data = await resp.json()
    return {
        "BTC": float(data["bitcoin"]["usd"]),
        "ETH": float(data["ethereum"]["usd"]),
        "USDT": float(data["tether"]["usd"]),
    }


async def build_rate_report() -> str:
    fiat = await fetch_fiat_rates()
    crypto = await fetch_crypto_usd()
    usd_rub = fiat.get("USD", 0)

    lines = ["<b>📊 Курсы на сегодня</b>\n", "<b>Валюты ЦБ РФ</b> (за 1 ед.)"]
    for code in ("USD", "EUR", "CNY", "GBP"):
        if code in fiat:
            label = FIAT_LABELS.get(code, code)
            lines.append(f"{label}: <b>{fiat[code]:.2f} ₽</b>")

    lines.append("\n<b>Крипта</b> (USD)")
    lines.append(f"₿ BTC: <b>${crypto['BTC']:,.0f}</b>")
    if usd_rub:
        lines.append(f"   ≈ <b>{crypto['BTC'] * usd_rub:,.0f} ₽</b>")
    lines.append(f"Ξ ETH: <b>${crypto['ETH']:,.0f}</b>")
    lines.append(f"₮ USDT: <b>${crypto['USDT']:.4f}</b>")

    return "\n".join(lines)


async def convert(amount: float, src: str, dst: str) -> str | None:
    src = src.upper()
    dst = dst.upper()
    fiat = await fetch_fiat_rates()
    crypto = await fetch_crypto_usd()

    def to_rub(code: str) -> float | None:
        if code == "RUB":
            return 1.0
        if code in fiat:
            return fiat[code]
        if code in crypto and "USD" in fiat:
            return crypto[code] * fiat["USD"]
        return None

    rub_per_src = to_rub(src)
    rub_per_dst = to_rub(dst)
    if rub_per_src is None or rub_per_dst is None:
        return None

    result = amount * rub_per_src / rub_per_dst
    return (
        f"<b>{amount:g} {src}</b> = <b>{result:,.2f} {dst}</b>\n"
        f"<i>по курсам ЦБ + CoinGecko</i>"
    )
