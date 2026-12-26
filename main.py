"""વિડિયો બનાવે (અને જરૂર હોય તો અપલોડ પણ).
ચલાવો:  python main.py
Environment (બધા વૈકલ્પિક): UPLOAD=no|private|schedule|public   DRY_RUN=1   PLATFORMS=youtube,facebook
  CONTENT_MODE=auto|queue|gemini   TOPIC="..."   SCRIPT_JSON=file.json
  GEMINI_API_KEY / GEMINI_API_KEYS (કૉમા થી અનેક)   PEXELS_API_KEY
  YT_CLIENT_ID YT_CLIENT_SECRET YT_REFRESH_TOKEN   FB_PAGE_ID FB_PAGE_TOKEN"""
import os, sys, re, json, asyncio
from pathlib import Path

HERE = Path(__file__).resolve().parent
os.environ.setdefault("SARKARI_ROOT", str(HERE))
sys.path.insert(0, str(HERE))
import content, photos, publish, notify, news

g = {"__name__": "sarkari"}
for n in ("part1", "part2", "part3a", "part3b", "cellA", "extra"):
    exec(compile((HERE / "parts" / f"{n}.py").read_text(encoding="utf-8"), n, "exec"), g)

UPLOAD = os.environ.get("UPLOAD", "no").lower()                    # no = ફક્ત વિડિયો બનાવો
DRY = os.environ.get("DRY_RUN") == "1"
PLATS = [p.strip() for p in os.environ.get("PLATFORMS", "youtube,facebook").split(",") if p.strip()]
Stop = g["Stop"]
ROOT = HERE
OUT = g["OUT"]


def log(*a):
    print(*a, flush=True)


# ---- build_desc ને પકડી રાખો જેથી એ જ વર્ણન manifest માં જાય ----
descs = []
_orig_bd = g["build_desc"]


def _bd(kind, *a, **k):
    r = _orig_bd(kind, *a, **k)
    descs.append((kind, r))
    return r


g["build_desc"] = _bd


def sync_assets():
    """repo ની બહાર (root) મૂકેલા ફોટા/લોગો/બેનર આપમેળે સાચા ફોલ્ડરમાં લઈ લે.
    logo માટે: નામમાં 'logo' હોય તે. બેનર: 'youtube' + 'banner' -> YouTube, 'facebook'/'fb' + 'banner' -> Facebook."""
    import shutil
    BASE, LIB = g["BASE"], g["LIB"]
    exts = (".png", ".jpg", ".jpeg", ".webp")
    n = 0

    def put(src, folder, name):
        nonlocal n
        folder.mkdir(parents=True, exist_ok=True)
        t = folder / (name + src.suffix.lower())
        if not any((folder / (name + e)).exists() for e in exts):
            shutil.copy(src, t)
            n += 1

    for f in sorted(ROOT.iterdir()):
        if not f.is_file() or f.suffix.lower() not in exts:
            continue
        s = f.stem.lower()
        if "logo" in s:
            put(f, BASE / "brand", "logo"); put(f, BASE / "brand-fb", "logo")
        elif "banner" in s:
            if "facebook" in s or s.startswith("fb"):
                put(f, BASE / "brand-fb", "banner")
            elif "youtube" in s or s.startswith("yt"):
                put(f, BASE / "brand", "banner")
            else:
                put(f, BASE / "brand", "banner"); put(f, BASE / "brand-fb", "banner")
        else:
            put(f, LIB, s)
    for name in ("logo", "banner"):
        for a, b in ((BASE / "brand", BASE / "brand-fb"), (BASE / "brand-fb", BASE / "brand")):
            src = next((a / (name + e) for e in exts if (a / (name + e)).exists()), None)
            if src and not any((b / (name + e)).exists() for e in exts):
                put(src, b, name)
    log(f"📁 બહારના ફોટા/લોગો લીધા: {n}. library માં કુલ ફોટા: {len(list(LIB.glob('*.*')))}. "
        f"લોગો: {'છે' if any((BASE / 'brand' / ('logo' + e)).exists() for e in exts) else 'નથી'}")


LABEL_PHOTO = {
    "स्वागत": ["docs_original", "center", "portal_site"], "परिचय": ["docs_original", "portal_site", "center"],
    "क्या है?": ["portal_site", "status_check", "docs_original"], "दस्तावेज़": ["docs_original", "birth_certificate"],
    "स्टेप": ["portal_site", "app_screen", "phone_number"], "फीस": ["receipt_warning", "docs_original"],
    "कहाँ जाएँ?": ["center", "appointment"], "सावधानी": ["scam_warning", "aadhaar_otp", "otp_face"],
    "सारांश": ["status_check", "docs_original", "center"], "ज़रूरी सूचना": ["scam_warning", "status_check"],
    "समापन": ["docs_original", "center"],
}


KEY_RULES = [
    (("फर्जी", "ठग", "धोखा", "सावधान रहें", "फ्रॉड"), "scam_warning"),
    (("शुल्क", "फीस", "भुगतान", "रसीद"), "receipt_warning"),
]


def fill_photos(d):
    """જે scene માં ફોટો-key નથી કે ફાઇલ નથી ત્યાં લેબલ મુજબ library નો ફોટો ગોઠવે (સતત એક જ ફોટો ન આવે)."""
    have = lambda k: bool(k) and g["get_photo"](k) is not None
    changed = 0
    for t in d.get("topics", []):
        prev = None
        t["scenes"] = scenes = [list(s) for s in (t.get("scenes") or [])]
        for sc in scenes:
            if len(sc) < 4:
                continue
            txt = (sc[1] or "") + " " + (sc[2] or "")
            for words, key in KEY_RULES:
                if any(w in txt for w in words) and have(key) and sc[3] != key and key != prev:
                    sc[3] = key
                    changed += 1
                    break
            if have(sc[3]) and sc[3] != prev:
                prev = sc[3]
                continue
            if have(sc[3]):
                prev = sc[3]
                continue
            if sc[3] and sc[3] in g["ORIG"] and g["ORIG"][sc[3]][3] in ("auto", "comp"):
                prev = sc[3]
                continue
            for k in LABEL_PHOTO.get(sc[0], ["docs_original"]):
                if have(k) and k != prev:
                    sc[3] = k
                    changed += 1
                    break
            prev = sc[3]
        t["scenes"] = [tuple(s) for s in scenes]
    if changed:
        log(f"🖼️ ફોટા વગરના {changed} scene માં library નો ફોટો ગોઠવ્યો.")


def apply_extras(d):
    for k, v in (d.get("orig") or {}).items():
        g["ORIG"][k] = tuple(v)
    for k, v in (d.get("aliases") or {}).items():
        g["ALIASES"][k] = list(v)
    for k, v in (d.get("photos") or {}).items():
        g["ORIG"].setdefault(k, (k, v, "", "opt"))


def gemini_keys():
    raw = os.environ.get("GEMINI_API_KEYS", "") + "," + os.environ.get("GEMINI_API_KEY", "")
    return [k for k in dict.fromkeys(re.split(r"[,\s]+", raw)) if k]


def make_content(day):
    if os.environ.get("SCRIPT_JSON"):
        d = json.loads(Path(os.environ["SCRIPT_JSON"]).read_text(encoding="utf-8"))
        apply_extras(d)
        d = content.validate(d, set(g["ORIG"]))
        d["_grounded"] = True
        return d, None
    mode = os.environ.get("CONTENT_MODE", "auto")
    if mode == "queue":
        d, name = content.load_queue(ROOT, day.isoformat())
        if d:
            log(f"📄 તૈયાર સ્ક્રિપ્ટ વાપરું છું: {name}")
            apply_extras(d)
            d = content.validate(d, set(g["ORIG"]))
            d["_grounded"] = True
            return d, name
        if mode == "queue":
            raise Stop("content/ ફોલ્ડરમાં નવી (વપરાયા વગરની) સ્ક્રિપ્ટ નથી. નવી .json ફાઇલ ઉમેરો.")
        log("ℹ️ content/ માં નવી સ્ક્રિપ્ટ નથી, Gemini થી બનાવું છું.")
    keys = gemini_keys()
    if not keys:
        raise Stop("content/ માં નવી સ્ક્રિપ્ટ નથી અને GEMINI_API_KEY પણ નથી.")
    pk = sorted(k for k, v in g["ORIG"].items() if v[3] in ("need", "opt"))
    topic, line = content.pick_topic(ROOT)
    log(f"📝 વિષય: {topic}")
    last = None
    for i, key in enumerate(keys, 1):
        try:
            log(f"🔑 Gemini key {i}/{len(keys)}")
            d, grounded = content.generate(topic, g["hi_date"](day), pk, g["MODELS"], key,
                                           rounds=1 if len(keys) > 1 else 3,
                                           avoid="; ".join(content.recent_titles(ROOT)),
                                           key_desc={k: v[0] for k, v in g["ORIG"].items()})
            d["_grounded"] = grounded
            apply_extras(d)
            return d, line
        except RuntimeError as e:
            last = e
            log("  ⚠️", str(e)[:200])
    raise Stop(f"બધી Gemini key નિષ્ફળ. {last}")


def install(d):
    g["SCRIPT"] = {k: d[k] for k in ("id", "title", "short", "yt_title", "tags", "site", "source", "links",
                                       "intro", "intro_shown", "outro", "topics")}
    g["ADS"] = d["ads"]
    g["DESC"] = d["desc"]
    g["FULL_HOOK"], g["FULL_HOOK_SHOWN"] = d["full_hook"], d["full_hook_shown"]
    g["VIDEO_LINKS"].clear()


def used_keys(d):
    ks = {sc[3] for tp in d["topics"] for sc in tp["scenes"]}
    ks |= {p[2] for ad in d["ads"] for p in ad["points"]}
    ks.discard(None)
    return ks


async def run_platform(pf, day, items):
    S = g["SCRIPT"]
    base = f"{S['id']}-{pf}-{day.isoformat()}"
    g["MAKE_FULL"], g["MAKE_ADS"], g["PREVIEW"] = True, True, False
    descs.clear()
    await g["make_platform"](pf, day)
    full = next(r for k, r in descs if k == "full")
    ads = [r for k, r in descs if k == "ad"]
    tags = [t.strip() for t in S["tags"].split(",") if t.strip()]
    items.append({"pf": pf, "kind": "full", "file": f"{base}.mp4", "thumb": f"{base}.jpg",
                  "title": S["yt_title"] if pf == "youtube" else S["title"], "desc": full, "tags": tags})
    for i, ad in enumerate(g["ADS"][:2], 1):
        items.append({"pf": pf, "kind": "ad", "n": i, "file": f"{base}-ad{i}.mp4",
                      "title": f"{ad['title']} | {S['short']} #Shorts", "desc": ads[i - 1], "tags": tags + ["Shorts"]})


async def main():
    g["RUN"] = PLATS
    day = g["today"]()
    if os.environ.get("GITHUB_EVENT_NAME") == "schedule" and os.environ.get("SLOT") == "2" and os.environ.get("ONE_PER_DAY", "1") == "1":
        log("ℹ️ હવે રોજ એક જ વિષય બને છે (સવારનો રન). આ બીજો રન છોડ્યો.")
        (OUT / "SKIPPED.txt").write_text("skipped second run", encoding="utf-8")
        return
    sync_assets()
    d, used_name = make_content(day)
    grounded = d.get("_grounded", True)
    fill_photos(d)
    install(d)
    (OUT / f"script-{day.isoformat()}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    log(f"📅 {g['hi_date'](day)} | વિષય-id: {d['id']} | UPLOAD={UPLOAD} | DRY_RUN={DRY}")
    text_cards = {k for k, v in g["ORIG"].items() if v[3] in ("auto", "comp")}
    await asyncio.to_thread(photos.ensure_photos, used_keys(d), g["LIB"], lambda k: g["get_photo"](k) is not None,
                            d.get("shots"), log, text_cards, d.get("photos"), gemini_keys())
    if not (g["get_logo"]() is not None):
        log("⚠️ લોગો નથી (sarkari-channel/brand/logo.png). હમણાં 'NC' વર્તુળ આવશે.")
    items = []
    for pf in PLATS:
        await run_platform(pf, day, items)
    news_items = []
    if os.environ.get("NEWS", "1") != "0" and not os.environ.get("SCRIPT_JSON") and gemini_keys():
        try:
            news_items = await asyncio.to_thread(news.make_news, g, day, gemini_keys(), g["MODELS"], OUT, log)
            if not news_items:
                log("ℹ️ આજે ન્યૂઝ-પોસ્ટ ન બની (ભરોસાપાત્ર ખબર ન મળી કે સર્ચ ચાલ્યું નહીં), છોડી.")
        except Exception as e:
            log(f"⚠️ ન્યૂઝ-પોસ્ટમાં ભૂલ ({str(e)[:100]}), છોડી.")
    man = {"date": day.isoformat(), "id": d["id"], "grounded": grounded, "items": items, "news": news_items}
    (OUT / "manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    log("📦 વિડિયો તૈયાર. manifest.json બન્યું.")
    try:
        await asyncio.to_thread(notify.send_all, OUT, items, log, news_items)
    except Exception as e:
        log(f"⚠️ Telegram બાકી ({str(e)[:80]})")
    if UPLOAD in ("private", "public", "schedule"):
        priv = UPLOAD
        if priv in ("public", "schedule") and not grounded:
            priv = "private"
            log("⚠️ સર્ચ વગરની સ્ક્રિપ્ટ છે, એટલે private અપલોડ કર્યું.")
        wb = None
        if priv == "schedule":
            spec = os.environ.get("PUBLISH_TIMES", "")
            if "=" in spec or not spec.strip():
                wb = lambda it: publish.item_when(spec, it)
                log(f"⏰ દરેક વિડિયોનો અલગ સમય (IST): {spec}")
            else:
                wb = publish.compute_when(spec, int(os.environ.get("SLOT", "1") or 1))
                log(f"⏰ પ્રકાશન સમય: {wb.strftime('%d-%m-%Y %H:%M')} IST")
        nf = publish.publish(items, OUT, priv, log, wb)
        man["items"] = items
        (OUT / "manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
        if nf:
            log("⚠️ કેટલાક અપલોડ બાકી છે (ઉપર જુઓ). વિડિયો Release માં સચવાશે; પછી action=publish ચલાવો.")
    if not DRY:
        content.mark_used(ROOT, used_name)
        content.note_title(ROOT, d.get("title", d["id"]))
    log("🎉 બધું પૂરું.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Stop as e:
        log("❌", e)
        sys.exit(1)
    except Exception as e:
        log("❌ ભૂલ:", repr(e))
        sys.exit(1)
