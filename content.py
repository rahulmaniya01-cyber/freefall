"""Gemini (Google Search સાથે) થી રોજની સ્ક્રિપ્ટ બનાવે: SCRIPT, ADS, DESC.
આ જ માળખું તમારા સેલ B1/B2 જેવું છે, એટલે બાકીનો કોડ બદલવો પડતો નથી."""
import json, os, re, time
import requests

LABELS = ["परिचय", "क्या है?", "दस्तावेज़", "स्टेप", "फीस", "कहाँ जाएँ?", "सावधानी", "सारांश"]
DEFAULT_TOPIC = "इस हफ़्ते की सबसे ज़रूरी सरकारी भरतियाँ और उनकी आखिरी तारीखें"

PROMPT = """तुम "न्यूज़ कार्टून" चैनल के लिए हिंदी वीडियो-स्क्रिप्ट लेखक हो। चैनल आम लोगों को सरकारी और ज़रूरी दस्तावेज़ों, फॉर्मों और प्रक्रियाओं (भारत और विदेश के भी) की जानकारी आसान भाषा में देता है। आज की तारीख: {date} (IST)।
विषय: {topic}

पहले Google Search से ताज़ा और आधिकारिक जानकारी (सरकारी वेबसाइट, आधिकारिक अधिसूचना) खोजो।
सख़्त नियम:
- सिर्फ़ वही तथ्य लिखो जो आधिकारिक स्रोत में मिले। तारीख, पदों की संख्या, फीस, पात्रता अंदाज़े से मत लिखो।
- जो बात पक्की न हो, उसकी जगह लिखो: "अधिसूचना में देखें"।
- जो तारीख आज ({date}) से पहले निकल चुकी हो उसे "आखिरी तारीख" की तरह मत दिखाओ।
- ठगी/एजेंट/फर्जी साइट से सावधान रहने की एक सलाह ज़रूर जोड़ो (भारत के लिए साइबर हेल्पलाइन 1930)। विदेशी विषय में उस देश की आधिकारिक वेबसाइट ही बताओ।
- अगर विषय कोई फॉर्म भरने का है, तो फॉर्म का हर खाना (field) क्रम से समझाओ: उसमें क्या लिखना है, कौन-सा दस्तावेज़ देखकर लिखना है और आम गलती क्या होती है।
- spoken = जो आवाज़ में बोला जाएगा (सरल बोलचाल की हिंदी, साफ़ और विस्तार से समझाओ: हर scene में 3 से 4 वाक्य, लगभग 40 से 60 शब्द)।
- shown = स्क्रीन पर दिखने वाला छोटा लिखा हुआ रूप, 2-3 पंक्तियाँ \\n से अलग, हर पंक्ति छोटी।
- intro और outro में चैनल का नाम "न्यूज़ कार्टून" ज़रूर बोलो; outro में "सब्सक्राइब करें" कहो।

सिर्फ़ एक JSON ऑब्जेक्ट लौटाओ (कोई और लिखावट नहीं, कोई ``` नहीं), इस ढाँचे में:
{{
 "id": "अंग्रेज़ी-छोटा-slug-जैसे-govt-jobs-dec",
 "title": "वीडियो का हिंदी शीर्षक",
 "short": "छोटा हिंदी टैगलाइन (30 अक्षर तक)",
 "yt_title": "YouTube शीर्षक (90 अक्षर तक, हिंदी)",
 "tags": "कॉमा से अलग 10-15 टैग",
 "site": "मुख्य आधिकारिक वेबसाइट का डोमेन",
 "source": "सरकारी स्रोत: <डोमेन>",
 "links": [["वेबसाइट का नाम", "https://..."]],
 "full_hook": "पहले 3 सेकंड का आकर्षक वाक्य",
 "full_hook_shown": "2 छोटी पंक्तियाँ",
 "intro": "स्वागत, चैनल का नाम और आज क्या बताएँगे",
 "intro_shown": "2 छोटी पंक्तियाँ",
 "outro": "समापन, सब्सक्राइब करें",
 "topics": [
   {{"name": "भाग का नाम", "scenes": [["लेबल", "spoken", "shown", "फोटो-key या null"]]}}
 ],
 "ads": [
   {{"title": "छोटा शीर्षक", "hook": "spoken hook", "hook_shown": "shown hook",
     "points": [["spoken", "shown", "फोटो-key या null"]]}}
 ],
 "desc": {{"headline": "...", "lead": "2 वाक्य", "points": ["4-6 बिंदु"], "hashtags": "#NewsCartoon #SarkariJankari #..."}},
 "photos": {{"key_name": "English description of a photo (no text, no logos, no real people)"}}
}}

ज़रूरी सीमाएँ (वीडियो विस्तृत होना चाहिए, कम से कम 7 से 10 मिनट, कुल लगभग 1200 से 1800 शब्द spoken):
- topics: 4 से 6 भाग; हर भाग में 7 से 10 scenes; हर भाग का आख़िरी scene लेबल "सारांश" का हो।
- भागों का क्रम (विषय के हिसाब से ढालो): (1) यह क्या है और क्यों ज़रूरी है, (2) ज़रूरी दस्तावेज़ों की पूरी सूची: हर दस्तावेज़ के लिए अलग scene जिसमें बताओ वह क्या है, उसकी ज़रूरत क्यों है और कहाँ से मिलेगा, (3) स्टेप बाय स्टेप ऑनलाइन प्रक्रिया और फॉर्म भरना: हर स्टेप या फॉर्म का हर खाना अलग scene (कौन-सी साइट खोलें, कौन-सा बटन दबाएँ, कौन-सा खाना है, उसमें क्या भरें), (4) ऑफलाइन/केंद्र पर तरीका, फीस और समय, (5) आम गलतियाँ, ठगी से बचाव और सावधानियाँ, (6) सवाल-जवाब या आगे क्या करें।
- shown छोटा रखो (2-3 पंक्तियाँ, हर पंक्ति 25 अक्षर तक) पर spoken में पूरी विस्तृत बात बोलो।
- "स्टेप" वाले scene में shown की आख़िरी पंक्ति रास्ता हो, तीर "→" के साथ, 2 से 4 छोटे शब्द (जैसे: "पोर्टल → लॉगिन → फॉर्म")।
- "सारांश" scene का shown: 3 से 5 पंक्तियाँ, हर पंक्ति में एक याद रखने वाली बात (20 अक्षर तक, बिना बुलेट के); यह स्क्रीन पर चेकलिस्ट बनकर दिखेगा।
- लेबल सिर्फ़ इनमें से: {labels}
- ads: ठीक 2 विज्ञापन, हर एक में 3 से 4 points।
- हर scene के लिए इस सूची से सबसे करीबी फोटो-key ज़रूर चुनो (null सिर्फ़ आखिरी विकल्प), और लगातार दो scene में एक ही फोटो न दो: {keys}
- अगर किसी scene के लिए सूची में सही फोटो नहीं है, तो "photos" में नया key (छोटा snake_case अंग्रेज़ी, अधिकतम 8 नए) और उसका अंग्रेज़ी वर्णन दो, और scene में वही key लिखो। वर्णन में लिखावट, लोगो, सरकारी चिह्न या असली व्यक्ति न हों।
- ये विषय पहले बन चुके हैं, दोहराओ मत: {avoid}
"""


AUTO_TOPICS = [
    "ताज़ा सरकारी भरतियाँ जिनकी आखिरी तारीख नज़दीक है (UPSC, SSC, रेलवे, बैंक, राज्य भरती)",
    "आधार कार्ड से जुड़ी कोई ज़रूरी प्रक्रिया या नया नियम",
    "पैन कार्ड या आयकर से जुड़ी ज़रूरी प्रक्रिया या ताज़ा सूचना",
    "केंद्र सरकार की कोई लोकप्रिय योजना और आवेदन का तरीका",
    "ज़रूरी सरकारी दस्तावेज़ (राशन कार्ड, वोटर आईडी, लाइसेंस) बनवाने की प्रक्रिया",
    "ऑनलाइन ठगी और साइबर सुरक्षा की ताज़ा सावधानियाँ",
]


def recent_titles(root, n=25):
    f = root / "state" / "used_titles.txt"
    return f.read_text(encoding="utf-8").splitlines()[-n:] if f.exists() else []


def note_title(root, title):
    f = root / "state" / "used_titles.txt"
    f.parent.mkdir(exist_ok=True)
    with f.open("a", encoding="utf-8") as fh:
        fh.write(str(title).replace("\n", " ") + "\n")


def pick_topic(root):
    t = os.environ.get("TOPIC", "").strip()
    if t:
        return t, None
    q = root / "topics.txt"
    used = root / "state" / "used_topics.txt"
    done = set(used.read_text(encoding="utf-8").splitlines()) if used.exists() else set()
    if q.exists():
        for line in q.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and line not in done:
                return line, line
    n = len(recent_titles(root, 100000))
    return AUTO_TOPICS[n % len(AUTO_TOPICS)] + " (Google Search से ताज़ा और सबसे ज़रूरी चीज़ चुनो)", None


def mark_used(root, line):
    if not line:
        return
    used = root / "state" / "used_topics.txt"
    used.parent.mkdir(exist_ok=True)
    with used.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def _extract_json(text):
    text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
    a, b = text.find("{"), text.rfind("}")
    if a < 0 or b < 0:
        raise ValueError("JSON મળ્યો નહીં")
    return json.loads(text[a:b + 1])


def validate(d, keys):
    """ખોટું હોય તો ValueError; સાચું હોય તો સાફ કરેલું dict પાછું આપે."""
    need = ["id", "title", "short", "yt_title", "tags", "site", "links", "full_hook", "full_hook_shown",
            "intro", "intro_shown", "outro", "topics", "ads", "desc"]
    for k in need:
        if not d.get(k):
            raise ValueError(f"'{k}' ખૂટે છે")
    ph = {}
    for k, v in (d.get("photos") or {}).items():
        if re.fullmatch(r"[a-z][a-z0-9_]{2,30}", str(k)) and isinstance(v, str) and len(ph) < 8:
            ph[k] = v[:220]
    d["photos"] = ph
    keys = set(keys) | set(ph)
    d["id"] = re.sub(r"[^a-z0-9\-]+", "-", str(d["id"]).lower()).strip("-")[:40] or "video"
    d["source"] = d.get("source") or f"सरकारी स्रोत: {d['site']}"
    d["links"] = [tuple(x) for x in d["links"] if len(x) == 2] or [("सरकारी वेबसाइट", "https://" + d["site"])]
    if not 2 <= len(d["topics"]) <= 8:
        raise ValueError("topics ની સંખ્યા ખોટી")
    for tp in d["topics"]:
        if not 3 <= len(tp["scenes"]) <= 14:
            raise ValueError("scenes ની સંખ્યા ખોટી")
        fixed = []
        for sc in tp["scenes"]:
            if len(sc) != 4:
                raise ValueError("scene ઢાંચો ખોટો")
            lab, sp, sh, key = sc
            if lab not in LABELS:
                lab = "क्या है?"
            fixed.append((lab, str(sp), str(sh), key if key in keys else None))
        tp["scenes"] = fixed
    if len(d["ads"]) < 2:
        raise ValueError("2 ads જોઈએ")
    for ad in d["ads"]:
        if not 2 <= len(ad["points"]) <= 5:
            raise ValueError("ad points ખોટા")
        ad["points"] = [(str(p[0]), str(p[1]), p[2] if len(p) > 2 and p[2] in keys else None) for p in ad["points"]]
    d["tags"] = ", ".join(t.strip() for t in str(d["tags"]).split(",") if t.strip())
    d["desc"].setdefault("hashtags", "#SarkariJankari")
    return d


EXCLUDE = ("image", "tts", "live", "audio", "embedding", "vision", "robotics", "computer", "exp")


def list_models(api_key):
    try:
        r = requests.get("https://generativelanguage.googleapis.com/v1beta/models",
                         headers={"x-goog-api-key": api_key}, params={"pageSize": 200}, timeout=60)
        if r.ok:
            return [m["name"].split("/")[-1] for m in r.json().get("models", [])
                    if "generateContent" in m.get("supportedGenerationMethods", [])]
    except Exception:
        pass
    return []


def pick_models(preferred, api_key):
    """તમારી key માં જે model ખરેખર છે તે જ વાપરે (404 ટાળવા)."""
    avail = list_models(api_key)
    if not avail:
        return list(preferred)
    flash = [m for m in avail if "flash" in m and not any(x in m for x in EXCLUDE)]
    first = [m for m in preferred if m in avail]
    rest = sorted((m for m in flash if m not in first),
                  key=lambda m: ("lite" in m, "preview" in m, m))
    return (first + rest)[:8] or list(preferred)


def _post(model, prompt, key, search):
    body = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.3, "maxOutputTokens": 32768}}
    if search:
        body["tools"] = [{"google_search": {}}]
    return requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                         headers={"x-goog-api-key": key, "Content-Type": "application/json"}, json=body, timeout=300)


def generate(topic, day_text, keys, models, api_key, rounds=3, avoid="", key_desc=None):
    """(સ્ક્રિપ્ટ, grounded) પાછું આપે. grounded=False એટલે Google Search વગર બની (ચકાસવી પડે)."""
    prompt = PROMPT.format(date=day_text, topic=topic, labels=" | ".join(LABELS), keys=", ".join(f"{k} ({(key_desc or {}).get(k)})" if (key_desc or {}).get(k) else k for k in keys), avoid=avoid or "कोई नहीं")
    models = pick_models(models, api_key)
    print("🤖 Gemini models:", ", ".join(models), flush=True)
    modes = [True] + ([False] if os.environ.get("ALLOW_NO_SEARCH", "1") == "1" else [])
    last = ""
    for search in modes:
        if not search:
            print("⚠️ Google Search ચાલ્યું નહીં. સર્ચ વગર સ્ક્રિપ્ટ બનાવું છું (વિડિયો private રહેશે).", flush=True)
        q429 = 0
        for rnd in range(1 if search else rounds):
            if search and q429 >= 3:
                break
            for m in models:
                if search and q429 >= 3:
                    break
                for attempt in range(2):
                    try:
                        r = _post(m, prompt, api_key, search)
                    except Exception as e:
                        last = f"{m}: {str(e)[:100]}"
                        break
                    if r.status_code in (401, 403):
                        raise RuntimeError("Gemini API key ખોટી કે અધિકાર નથી: " + r.text[:200])
                    if r.status_code == 429:
                        last = f"{m}: 429 {r.text[:160]!r}"
                        print("  ⏳", last, flush=True)
                        q429 += 1
                        if search and q429 >= 3:
                            break
                        if "limit: 0" in r.text:      # આ model/સર્ચ માટે quota જ નથી, રાહ જોવી નકામી
                            break
                        mt = re.search(r'retry in ([0-9.]+)s|"retryDelay":\s*"([0-9.]+)s"', r.text)
                        wait = float(next(g for g in mt.groups() if g)) if mt else 30
                        if attempt == 0:
                            time.sleep(min(wait + 2, 75))
                            continue
                        break
                    if not r.ok:
                        last = f"{m}: HTTP {r.status_code} {r.text[:120]!r}"
                        print("  ⚠️", last, flush=True)
                        break
                    try:
                        parts = r.json()["candidates"][0]["content"]["parts"]
                        text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
                        d = validate(_extract_json(text), set(keys))
                        print(f"  ✅ સ્ક્રિપ્ટ બની ({m}, search={search})", flush=True)
                        return d, search
                    except Exception as e:
                        last = f"{m}: જવાબ બરાબર નથી {str(e)[:100]}"
                        print("  ⚠️", last, flush=True)
                        break
            if not (search and q429 >= 3):
                time.sleep(15)
    raise RuntimeError("સ્ક્રિપ્ટ બની નહીં. છેલ્લી ભૂલ: " + last)


def load_queue(root, today_iso):
    """content/ ફોલ્ડરની તૈયાર સ્ક્રિપ્ટમાંથી પહેલી વપરાયા વગરની અને જૂની ન થયેલી લે છે."""
    cdir = root / "content"
    used_f = root / "state" / "used_topics.txt"
    done = set(used_f.read_text(encoding="utf-8").splitlines()) if used_f.exists() else set()
    if not cdir.exists():
        return None, None
    for p in sorted(cdir.glob("*.json")):
        if p.name in done:
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        vu = d.get("valid_until")
        if vu and today_iso > vu:
            print(f"⏭️ {p.name}: જૂની થઈ ગઈ ({vu} પછી), છોડી.", flush=True)
            continue
        return d, p.name
    return None, None
