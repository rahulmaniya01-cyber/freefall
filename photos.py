"""ફોટા ઓટો મેળવે (ફક્ત જ્યાં તમારી library માં ફોટો ન હોય ત્યાં).
ક્રમ: 1) તમારી library  2) સરકારી વેબસાઇટનો સાચો સ્ક્રીનશોટ  3) AI ફોટો (Gemini / OpenAI)  4) Pexels નો સાચો ફોટો  5) સાદું કાર્ડ.
આધાર/PAN જેવા દસ્તાવેજ માટે AI ફક્ત કાલ્પનિક સાદું ચિત્ર બનાવે છે (સાચા નંબર, લોગો, ચિહ્ન, ચહેરા વગર)."""
import base64, hashlib, io, os, datetime
from pathlib import Path
import requests

# સરકારી વેબસાઇટના સાચા સ્ક્રીનશોટ (સ્ક્રિપ્ટ JSON માં "shots": {"key": "url"} થી વધુ ઉમેરી શકાય)
SHOTS = {
    "up_portal": "https://upsconline.nic.in/",
    "up_notice": "https://upsc.gov.in/",
    "rbi_portal": "https://opportunities.rbi.org.in/",
    "pan_aadhaar_link": "https://www.incometax.gov.in/iec/foportal/",
    "digilocker": "https://www.digilocker.gov.in/",
    "scam_warning": "https://cybercrime.gov.in/",
    "app_screen": "https://uidai.gov.in/",
    "status_check": "https://uidai.gov.in/",
    "appointment": "https://uidai.gov.in/",
}

# સામાન્ય દૃશ્યોના સાચા ફોટા (Pexels). દસ્તાવેજ/ID ના ફોટા અહીં નથી.
STOCK = {
    "center": "government service counter india computer operator",
    "docs_original": "handing documents to clerk at office counter",
    "new_home": "indian newly married couple at home door",
    "baby_aadhaar": "indian baby with parents",
    "parents_child": "parents with young child at office counter",
    "child_biometric": "child fingerprint scanner",
    "phone_number": "person using smartphone keypad",
    "otp_face": "smartphone face scan authentication",
    "aadhaar_otp": "otp message on smartphone",
    "receipt_warning": "payment receipt cash hand",
    "minor_pan": "parent and child filling form",
    "job_photo_sign": "online form photo upload laptop",
}


DOC_WORDS = ("card", "aadhaar", "pan_", "_pan", "passport", "licen", "certificate", "receipt", "form", "slip", "docs", "document")
UI_WORDS = ("portal", "site", "screen", "app", "status", "notice", "appointment", "digilocker", "otp", "link")
ILLUS = {"aadhaar": "an identity card", "pan": "a tax card", "licen": "a licence card", "passport": "a passport booklet",
         "receipt": "a payment receipt", "form": "an application form", "certificate": "a certificate", "docs": "a set of documents"}

STYLE_NO = ("No text, no letters, no numbers, no logos, no government emblems, no QR codes, no real people's faces, no watermark.")


def build_prompt(key, desc=None):
    k = key.lower()
    if desc:
        return f"Photorealistic wide photo, natural light, India setting. {desc}. {STYLE_NO}"
    words = k.replace("_", " ")
    if any(w in k for w in DOC_WORDS):
        noun = next((v for kk, v in ILLUS.items() if kk in k), "a document")
        return (f"Clean flat vector illustration of {noun} ({words}) shown as a stylised, clearly fictional generic card "
                f"with plain grey placeholder bars instead of any text, on a soft blue background, simple, friendly. {STYLE_NO}")
    if any(w in k for w in UI_WORDS):
        return (f"Flat illustration of a generic smartphone and laptop showing an abstract web page with placeholder blocks, "
                f"topic: {words}. Soft colours, simple. {STYLE_NO}")
    return f"Photorealistic wide photo, natural light, India, scene about: {words}. {STYLE_NO}"


def _save(key, raw, lib, log, tag):
    from PIL import Image
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    if im.width > 1280:
        im = im.resize((1280, int(im.height * 1280 / im.width)))
    im.save(Path(lib) / f"{key}.jpg", quality=90)
    log(f"  🎨 {key}: {tag}")


def _image_models(api_key):
    try:
        import content
        names = [m for m in content.list_models(api_key) if "image" in m and "imagen" not in m]
    except Exception:
        names = []
    names.sort(key=lambda m: (0 if "flash-image" in m else 1, m))
    return names or ["gemini-2.5-flash-image"]


def _gemini_image(prompt, api_key, models):
    for m in models[:3]:
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                              headers={"x-goog-api-key": api_key},
                              json={"contents": [{"parts": [{"text": prompt}]}],
                                    "generationConfig": {"responseModalities": ["IMAGE", "TEXT"]}}, timeout=120)
            if not r.ok:
                continue
            for c in r.json().get("candidates", []):
                for part in (c.get("content") or {}).get("parts", []):
                    d = part.get("inlineData") or part.get("inline_data")
                    if d and d.get("data"):
                        return base64.b64decode(d["data"])
        except Exception:
            continue
    return None


def _openai_image(prompt):
    tok = os.environ.get("OPENAI_API_KEY", "").strip()
    if not tok:
        return None
    try:
        r = requests.post("https://api.openai.com/v1/images/generations", headers={"Authorization": f"Bearer {tok}"},
                          json={"model": "gpt-image-1", "prompt": prompt, "size": "1536x1024", "n": 1}, timeout=180)
        if r.ok:
            return base64.b64decode(r.json()["data"][0]["b64_json"])
    except Exception:
        pass
    return None


def _ai(key, desc, lib, gem_keys, models, state, log):
    prompt = build_prompt(key, desc)
    raw = None
    for gk in gem_keys:
        if state["fail"] >= 3:
            break
        raw = _gemini_image(prompt, gk, models)
        if raw:
            state["fail"] = 0
            break
        state["fail"] += 1
    if not raw:
        raw = _openai_image(prompt)
    if raw:
        try:
            _save(key, raw, lib, log, "AI ફોટો")
            return True
        except Exception as e:
            log(f"  ⚠️ {key}: AI ફોટો ખુલ્યો નહીં ({str(e)[:50]})")
    return False


def _screens(items, lib, log):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        log("ℹ️ playwright નથી, સ્ક્રીનશોટ છોડ્યા.")
        return
    bad = ("denied", "forbidden", "blocked", "403", "error", "not available", "captcha")
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 1280, "height": 900}, locale="en-IN")
        for key, url in items:
            try:
                pg = ctx.new_page()
                pg.goto(url, wait_until="domcontentloaded", timeout=45000)
                pg.wait_for_timeout(4000)
                title = (pg.title() or "").lower()
                if any(w in title for w in bad):
                    log(f"  ⚠️ {key}: સાઇટે અટકાવ્યું ({title[:30]})")
                else:
                    pg.screenshot(path=str(lib / f"{key}.png"))
                    log(f"  📸 {key}: {url}")
                pg.close()
            except Exception as e:
                log(f"  ⚠️ {key}: સ્ક્રીનશોટ ન બન્યો ({str(e)[:60]})")
        b.close()


def _pexels(key, query, lib, log):
    tok = os.environ.get("PEXELS_API_KEY", "").strip()
    if not tok:
        return
    try:
        r = requests.get("https://api.pexels.com/v1/search", headers={"Authorization": tok},
                         params={"query": query, "per_page": 12, "orientation": "landscape"}, timeout=40)
        ph = r.json().get("photos", []) if r.ok else []
        if not ph:
            log(f"  ⚠️ {key}: Pexels માં ફોટો ન મળ્યો")
            return
        idx = int(hashlib.md5((key + datetime.date.today().isoformat()).encode()).hexdigest(), 16) % min(8, len(ph))
        img = requests.get(ph[idx]["src"]["large"], timeout=60)
        if img.ok and len(img.content) > 5000:
            (lib / f"{key}.jpg").write_bytes(img.content)
            log(f"  🖼️ {key}: Pexels ફોટો")
    except Exception as e:
        log(f"  ⚠️ {key}: Pexels ભૂલ ({str(e)[:60]})")


def ensure_photos(keys, lib, have, extra_shots=None, log=print, skip=(), descs=None, gem_keys=()):
    """have(key) -> True જો ફોટો (library/alias/collage) પહેલેથી મળે છે."""
    lib = Path(lib)
    lib.mkdir(parents=True, exist_ok=True)
    descs = descs or {}
    shots = dict(SHOTS)
    shots.update(extra_shots or {})
    need = [k for k in sorted(set(keys)) if k and k not in skip and not have(k)]
    if not need:
        log("🖼️ બધા ફોટા પહેલેથી છે.")
        return
    log(f"🖼️ ફોટા ઓટો મેળવું છું: {', '.join(need)}")
    try:
        _screens([(k, shots[k]) for k in need if k in shots], lib, log)
    except Exception as e:
        log(f"  ⚠️ સ્ક્રીનશોટ સુવિધા ચાલી નહીં ({str(e)[:80]})")
    if os.environ.get("AI_IMAGES", "1") != "0" and (gem_keys or os.environ.get("OPENAI_API_KEY")):
        limit = int(os.environ.get("MAX_AI_IMAGES", "14"))
        models = _image_models(gem_keys[0]) if gem_keys else []
        state, made = {"fail": 0}, 0
        for k in need:
            if have(k) or made >= limit:
                continue
            if _ai(k, descs.get(k), lib, list(gem_keys), models, state, log):
                made += 1
    for k in need:
        if not have(k) and (k in STOCK or k in descs):
            _pexels(k, STOCK.get(k) or descs[k], lib, log)
    left = [k for k in need if not have(k)]
    if left:
        log(f"📝 આ ફોટા નથી મળ્યા (સાદું કાર્ડ આવશે; તમારો ફોટો library માં મૂકો): {', '.join(left)}")
