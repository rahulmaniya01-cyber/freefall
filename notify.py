"""બનેલા વિડિયો તમારા Telegram માં મોકલે (ત્યાંથી ગેલેરીમાં Save કરી શકાય).
જરૂરી Secrets: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID. ન હોય તો કંઈ કરતું નથી."""
import os
from pathlib import Path
import requests


def _post(method, data, fpath=None, field="video"):
    tok = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    url = f"https://api.telegram.org/bot{tok}/{method}"
    if fpath is None:
        return requests.post(url, data=data, timeout=60)
    with open(fpath, "rb") as fh:
        return requests.post(url, data=data, files={field: fh}, timeout=600)


def send_all(base, items, log=print, news_items=None):
    if not (os.environ.get("TELEGRAM_BOT_TOKEN") and os.environ.get("TELEGRAM_CHAT_ID")):
        log("ℹ️ Telegram સેટ નથી (વૈકલ્પિક), છોડ્યું.")
        return
    chat = os.environ["TELEGRAM_CHAT_ID"].strip()
    base = Path(base)
    ok = bad = 0
    try:
        _post("sendMessage", {"chat_id": chat, "text": "🎬 નવા વિડિયો તૈયાર છે. દરેક વિડિયો ખોલી ⋮ → Save to gallery દબાવો."})
    except Exception as e:
        log(f"⚠️ Telegram સંદેશ ન ગયો: {str(e)[:80]}")
    for it in items:
        p = base / it["file"]
        if not p.exists():
            continue
        cap = f"{it['pf']} | {'પૂરો વિડિયો' if it['kind'] == 'full' else 'જાહેરાત'}\n{it['title']}"[:1000]
        try:
            if p.stat().st_size > 49 * 1024 * 1024:
                log(f"⚠️ {p.name} 50MB થી મોટો, Telegram પર નથી મોકલ્યો (Releases માંથી લો).")
                bad += 1
                continue
            r = _post("sendVideo", {"chat_id": chat, "caption": cap, "supports_streaming": "true"}, p, "video")
            if r.ok:
                ok += 1
            else:
                bad += 1
                log(f"⚠️ Telegram: {r.status_code} {r.text[:120]}")
        except Exception as e:
            bad += 1
            log(f"⚠️ Telegram ભૂલ: {str(e)[:100]}")
    log(f"📲 Telegram: {ok} વિડિયો મોકલ્યા, {bad} નિષ્ફળ.")
    for it in (news_items or []):
        p = base / it["file"]
        try:
            r = _post("sendPhoto", {"chat_id": chat, "caption": "🗞️ ન્યૂઝ પોસ્ટ (Save કરી Facebook/Instagram/WhatsApp પર મૂકો)\n\n" + it["caption"]}, p, "photo")
            log("📲 ન્યૂઝ પોસ્ટ મોકલી" if r.ok else f"⚠️ ન્યૂઝ Telegram: {r.status_code}")
        except Exception as e:
            log(f"⚠️ ન્યૂઝ Telegram ભૂલ: {str(e)[:80]}")
