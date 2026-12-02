"""Literal numbers from the public dashboard of the '오늘의 국장' site (todaygukjang.kr).

Only a few plain values are kept for the 🤖 AI 기록 line: trade date, how many observation
candidates there are, the close result and its verification status. Stock names, titles and
anything else from the site never reach the writer. Any doubt returns {} so the line is left out.
"""

from datetime import date

import requests

from .market import is_krx_trading_day

HEADERS = {"User-Agent": "Mozilla/5.0 (today_stock.ai bot)"}


def _fetch(url: str, timeout: float) -> dict:
    resp = requests.get(url, headers=HEADERS, timeout=timeout)
    resp.raise_for_status()
    return resp.json()


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _day_result(data: dict, trade_date: str) -> dict:
    """The snapshot's dayResult, or that day's calendar entry when dayResult has no rate."""
    result = data["snapshot"].get("dayResult") or {}
    if result.get("returnRate") is None:
        result = next((c for c in data.get("calendar") or [] if c.get("tradeDate") == trade_date), {})
    return result


def _pick(data: dict, slot_name: str, today: date, ok_codes: list[str]) -> dict:
    snap = data["snapshot"]
    trade_date = today.isoformat()
    if snap.get("tradeDate") != trade_date:
        return {}
    if str(snap.get("dataStatusCode") or "").upper() not in ok_codes:
        return {}
    stocks = snap.get("stocks") or []
    if not stocks:
        return {}
    picked = {"tradeDate": trade_date, "candidateCount": len(stocks)}
    # Before the open there is no close result yet, so the morning post only gets the count.
    if slot_name == "morning":
        return picked
    result = _day_result(data, trade_date)
    rate = result.get("returnRate")
    if not _is_number(rate):
        return {}
    # Same text as the site's number, only with a + sign on gains (no rounding).
    return picked | {
        "returnRate": rate,
        "returnText": f"{'+' if rate > 0 else ''}{rate}%",
        "performanceStatus": str(result.get("performanceStatus") or "UNVERIFIED"),
    }


def fetch_site_data(site_cfg: dict, slot_name: str, today: date) -> dict:
    """Empty unless the site has normal data for today's KRX trading day."""
    conf = site_cfg.get("data", {})
    if slot_name not in conf.get("slots", []) or not is_krx_trading_day(today):
        return {}
    try:
        data = _fetch(conf["api"], conf.get("timeout", 8))
        picked = _pick(data, slot_name, today, [c.upper() for c in conf.get("ok_codes", [])])
    except Exception as e:  # any network or format problem just leaves the block empty
        print(f"[site] 사이트 자료를 못 받아서 비워둬요 ({type(e).__name__})")
        return {}
    if not picked:
        print("[site] 오늘 사이트 자료가 정상 상태가 아니라서 비워둬요")
    return picked
