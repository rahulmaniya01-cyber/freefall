"""રોજની મોટી ઘટનાઓની ન્યૂઝ-પોસ્ટ (ઊભું ફોટો કાર્ડ 1080x1920, Instagram/Facebook Story જેવું).
Google Search થી ખબર મળે તો જ બને (અફવા ન ફેલાય એટલે સર્ચ વગર કશું બનતું નથી)."""
import base64, io, json, os, re
from pathlib import Path
import requests
from PIL import Image, ImageDraw

import content
import photos

PROMPT = """तुम "न्यूज़ कार्टून" चैनल की न्यूज़-डेस्क हो। आज की तारीख: {date} (IST)।
Google Search से पिछले 24 घंटे की {n} सबसे बड़ी और पक्की खबरें खोजो। भारत को प्राथमिकता दो; कम से कम एक खबर आम लोगों के काम की हो (सरकारी नियम, योजना, परीक्षा, दस्तावेज़, फीस, मौसम चेतावनी, अर्थव्यवस्था)। अगर दुनिया की कोई बहुत बड़ी घटना हुई हो तो एक खबर वह भी हो सकती है।
सख़्त नियम:
- सिर्फ़ वही लिखो जो भरोसेमंद स्रोत (सरकारी विज्ञप्ति या बड़े समाचार संस्थान) में पक्का मिला। अफ़वाह, अनुमान, आरोप, चुनावी/धार्मिक/सांप्रदायिक विवाद, हिंसा, हादसों में मृतकों की संख्या, निजी व्यक्तियों की जानकारी बिल्कुल नहीं।
- आँकड़े और तारीखें वही जो स्रोत में हों। शीर्षक में चौंकाने वाला झूठा दावा नहीं।
- हर खबर के साथ स्रोत का नाम दो (जैसे PIB, Times of India, Reuters)।
- photo_en: खबर का सिर्फ़ प्रतीकात्मक अंग्रेज़ी चित्र-वर्णन (असली व्यक्ति, लिखावट, लोगो, हिंसा के बिना)।
सिर्फ़ एक JSON ऑब्जेक्ट लौटाओ (कोई ``` नहीं):
{{"items": [{{"h1": "शीर्षक पंक्ति 1 (लाल रंग, 26 अक्षर तक)", "h2": "शीर्षक पंक्ति 2 (काली, 26 अक्षर तक)", "body": "3 से 4 वाक्य, सरल हिंदी, 250 अक्षर तक", "source": "स्रोत का नाम", "photo_en": "symbolic photo description", "hashtags": "#NewsCartoon #..."}}]}}
"""


def gen_news(day_text, keys, models, n=3, log=print):
    prompt = PROMPT.format(date=day_text, n=n)
    for i, key in enumerate(keys, 1):
        ms = content.pick_models(models, key)
        q429 = 0
        for m in ms:
            try:
                r = content._post(m, prompt, key, True)
            except Exception as e:
                log(f"  ⚠️ news {m}: {str(e)[:80]}")
                continue
            if r.status_code == 429:
                q429 += 1
                if q429 >= 2:
                    break
                continue
            if not r.ok:
                continue
            try:
                parts = r.json()["candidates"][0]["content"]["parts"]
                text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
                items = content._extract_json(text).get("items", [])
                out = []
                for it in items[:n]:
                    if all(str(it.get(k, "")).strip() for k in ("h1", "h2", "body", "source")):
                        out.append({k: str(it.get(k, "")).strip() for k in ("h1", "h2", "body", "source", "photo_en", "hashtags")})
                if out:
                    log(f"📰 ન્યૂઝ: {len(out)} ખબર મળી ({m})")
                    return out
            except Exception as e:
                log(f"  ⚠️ news જવાબ બરાબર નથી: {str(e)[:80]}")
    return []


def _photo(it, keys, models, log):
    desc = it.get("photo_en") or "India daily life"
    prompt = (f"Photorealistic editorial illustration photo, India, natural light. Scene symbolising: {desc}. "
              "No text, no letters, no logos, no recognisable real people, no violence, no watermark.")
    if os.environ.get("AI_IMAGES", "1") != "0":
        for k in keys[:2]:
            raw = photos._gemini_image(prompt, k, photos._image_models(k))
            if raw:
                try:
                    return Image.open(io.BytesIO(raw)).convert("RGB"), "प्रतीकात्मक चित्र (AI)"
                except Exception:
                    pass
        raw = photos._openai_image(prompt)
        if raw:
            try:
                return Image.open(io.BytesIO(raw)).convert("RGB"), "प्रतीकात्मक चित्र (AI)"
            except Exception:
                pass
    tok = os.environ.get("PEXELS_API_KEY", "").strip()
    if tok:
        try:
            r = requests.get("https://api.pexels.com/v1/search", headers={"Authorization": tok},
                             params={"query": desc[:60], "per_page": 5, "orientation": "landscape"}, timeout=40)
            ph = r.json().get("photos", []) if r.ok else []
            if ph:
                img = requests.get(ph[0]["src"]["large"], timeout=60)
                return Image.open(io.BytesIO(img.content)).convert("RGB"), "प्रतीकात्मक चित्र"
        except Exception:
            pass
    return None, ""


def _cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def render_card(g, it, photo, tag, out):
    put, wrap, tw = g["put"], g["wrap"], g["tw"]
    W, H = 1080, 1920
    img = Image.new("RGB", (W, H), (246, 246, 244))
    d = ImageDraw.Draw(img)
    # ઉપરની પટ્ટી
    d.rounded_rectangle((40, 70, 1040, 230), 22, fill=(88, 90, 98))
    put(d, 80, 150, "न्यूज़ कार्टून", 62, (255, 255, 255))
    put(d, 82, 202, "त्वरित खबरें  •  आज की बड़ी बातें", 32, (225, 228, 235))
    logo = g["get_logo"]()
    av = g["circle_crop"](logo, 140) if logo is not None else g["fallback_logo"](140)
    img.paste(av, (880, 80), av if av.mode == "RGBA" else None)
    # શીર્ષક
    size = 70
    while True:
        l1, l2 = wrap(it["h1"], size, 960), wrap(it["h2"], size, 960)
        if len(l1) + len(l2) <= 3 or size <= 50:
            break
        size -= 4
    y = 330 + (3 - len(l1) - len(l2)) * size // 2
    for ln in l1:
        put(d, W / 2, y + size, ln, size, (205, 25, 45), center=True)
        y += int(size * 1.25)
    for ln in l2:
        put(d, W / 2, y + size, ln, size, (25, 25, 30), center=True)
        y += int(size * 1.25)
    # ફોટો
    top, ph = 640, 650
    if photo is not None:
        img.paste(_cover(photo, 1000, ph), (40, top))
        d.rectangle((38, top - 2, 1041, top + ph + 1), outline=(70, 70, 70), width=3)
        if tag:
            w = int(tw(tag, 26)) + 30
            d.rounded_rectangle((52, top + ph - 54, 52 + w, top + ph - 14), 10, fill=(40, 40, 45))
            put(d, 52 + w / 2, top + ph - 24, tag, 26, (255, 255, 255), center=True)
    else:
        d.rounded_rectangle((40, top, 1040, top + ph), 20, fill=(222, 228, 240), outline=(70, 70, 70), width=3)
        put(d, W / 2, top + ph / 2, "आज की खबर", 80, (60, 70, 120), center=True)
    # લખાણ
    size = 44
    while True:
        lines = wrap(it["body"], size, 960)
        if len(lines) * size * 1.42 <= 420 or size <= 34:
            break
        size -= 2
    y = top + ph + 40
    for ln in lines:
        put(d, W / 2, y + size, ln, size, (30, 30, 35), center=True)
        y += int(size * 1.42)
    put(d, W / 2, 1790, f"स्रोत: {it['source']}", 30, (110, 110, 118), center=True)
    d.line((120, 1822, 960, 1822), fill=(200, 200, 205), width=2)
    foot = "रोज़ जुड़ें: YouTube • News Cartoon"
    fs = 32
    while tw(foot, fs) > 980 and fs > 20:
        fs -= 2
    put(d, W / 2, 1872, foot, fs, (60, 60, 70), center=True)
    img.save(out, "PNG")


def make_news(g, day, keys, models, base, log=print, n=3):
    """ન્યૂઝ કાર્ડ બનાવી [{file, caption}] આપે. ખબર ન મળે તો ખાલી યાદી."""
    base = Path(base)
    base.mkdir(parents=True, exist_ok=True)
    items = gen_news(g["hi_date"](day), keys, models, n, log)
    out = []
    for i, it in enumerate(items, 1):
        photo, tag = _photo(it, keys, models, log)
        fn = f"news-{day.isoformat()}-{i}.png"
        render_card(g, it, photo, tag, base / fn)
        cap = f"{it['h1']} {it['h2']}\n\n{it['body']}\n\nस्रोत: {it['source']}\n{it.get('hashtags', '#NewsCartoon')}"
        out.append({"file": fn, "caption": cap[:1000]})
        log(f"🗞️ ન્યૂઝ પોસ્ટ {i}: {fn}")
    return out
