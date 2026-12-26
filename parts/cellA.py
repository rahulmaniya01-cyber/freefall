# ===== સેલ A: સેટિંગ + રનર (ભાગ 3 પછી એક જ વાર Run કરો) =====
assert "render" in globals() and "card_frame" in globals(), "પહેલા ભાગ 1, 2, 3 Run કરો."

# ---------- સેટિંગ ----------
RUN = ["youtube", "facebook"]   # ફક્ત એક જોઈએ તો ["youtube"]
MAKE_FULL = True                # પૂરો વિડિયો
MAKE_ADS = True                 # 2 જાહેરાત-સ્ટોરી
PREVIEW = False                 # True = ફક્ત 4 સીનનો ટેસ્ટ
AUTO_DOWNLOAD = True            # વિડિયો બને કે તરત ડાઉનલોડ
CARD_TEXT = "shown"             # સ્ક્રીન પર હિન્દી + English
VIDEO_LINKS = {}                # સેલ B માં ભરાશે

PLATFORMS = {
    "youtube": {"name": "News Cartoon", "speak": "न्यूज़ कार्टून", "brand": "brand", "voice": "hi-IN-MadhurNeural", "theme_shift": 0, "full_mode": "wide"},
    "facebook": {"name": "New Cartoon", "speak": "न्यू कार्टून", "brand": "brand-fb", "voice": "hi-IN-MadhurNeural", "theme_shift": 2, "full_mode": "tall"}}

# ---------- ઓટો ડાઉનલોડ ----------
if not getattr(render, "_wrapped", False):
    _orig_render = render

    async def render(scenes, mode, name, day, thumb=False):
        res = await _orig_render(scenes, mode, name, day, thumb)
        if AUTO_DOWNLOAD and files:
            try:
                files.download(str(res[0]))
                print(f"⬇️ ડાઉનલોડ શરૂ: {Path(res[0]).name}")
            except Exception as e:
                print("⚠️ ઓટો ડાઉનલોડ ન થયું, Drive માં સેવ છે:", e)
        return res
    render._wrapped = True

# ---------- પ્લેટફોર્મ સાધનો ----------
CUR = {}

def use_platform(pf):
    global CUR, CHANNEL, VOICE, BRAND, THEME_SHIFT
    CUR = dict(PLATFORMS[pf], platform=pf)
    CHANNEL, VOICE, BRAND, THEME_SHIFT = CUR["name"], CUR["voice"], BASE/CUR["brand"], CUR["theme_shift"]
    BG.clear()
    AV.clear()

def adapt(t):
    t = str(t).replace("सरकारी खबर कार्टून", CUR["speak"])
    if CUR["platform"] == "facebook":
        t = t.replace("सब्सक्राइब करें", "फ़ॉलो करें").replace("चैनल", "पेज")
    return t

def mk(label, spoken, shown, key, title, theme, si, n, pose=None, hook=False, tip=None):
    sp = adapt(spoken)
    if hook:
        HOOK_TEXTS.add(sp)
    return {"label": label, "spoken": sp, "shown": adapt(shown), "photo": key, "title": title, "theme": theme,
            "si": si, "n": n, "pose": pose, "hook": hook, "tip": tip}

def topic_scenes(i):
    tp = SCRIPT["topics"][i]
    n = len(tp["scenes"])
    out = [mk(l, s, sh, k, tp["name"], i + 1, si, n) for si, (l, s, sh, k) in enumerate(tp["scenes"])]
    for o in out:
        o["part"] = (i + 1, len(SCRIPT["topics"]))
    return out

def ad_scenes(ad, idx):
    th = 4 + idx
    n = len(ad["points"]) + 2
    hk = next((p[2] for p in reversed(ad["points"]) if p[2]), None)
    sc = [mk("जानिए", ad["hook"], ad["hook_shown"], hk, ad["title"], th, 0, n, "wave", hook=True)]
    for j, (sp, sh, key) in enumerate(ad["points"], 1):
        sc.append(mk(f"टिप {j}", sp, sh, key, ad["title"], th, j, n, tip=j))
    if CUR["platform"] == "youtube":
        spk, shw = "डिस्क्रिप्शन", "लिंक डिस्क्रिप्शन में है"
    else:
        spk, shw = "कैप्शन", "लिंक कैप्शन में है"
    sc.append(mk("समापन", f"इस बारे में पूरी और आसान जानकारी हमारे पूरे वीडियो में है। वीडियो की लिंक {spk} में दी गई है। अभी देखिए।",
                 f"पूरा वीडियो देखें\n{shw}", None, ad["title"], th, n - 1, n, "thumb"))
    return sc

def fmt(s):
    return f"{int(s // 60)}:{int(s % 60):02d}"

def build_desc(kind, head, lead, pts, chapters, links, D, extra=""):
    pf = CUR["platform"]
    place, follow = ("चैनल", "सब्सक्राइब") if pf == "youtube" else ("पेज", "फ़ॉलो")
    tags = ("#" + CUR["name"].replace(" ", "") + " " + D.get("hashtags", "#SarkariJankari") + extra).strip()
    body = f"🇮🇳 {head}\n\n{lead}\n\n📌 इस वीडियो में जानिए:\n\n" + "\n".join("✅ " + p for p in pts) + "\n\n"
    if chapters:
        body += f"⏱️ चैप्टर:\n{chapters}\n\n"
    if kind == "ad":
        lk = VIDEO_LINKS.get(pf) or "[यहाँ पूरे वीडियो की लिंक डालें]"
        body += f"▶️ पूरा वीडियो यहाँ देखें:\n{lk}\n\n"
    body += (f"🌐 आधिकारिक सरकारी वेबसाइट:\n{links}\n\n"
             f"🇮🇳 {CUR['name'].upper()} – सरकारी योजनाओं और जरूरी दस्तावेज़ों की सरल जानकारी\n\n"
             "📢 वीडियो को अपने परिवार और दोस्तों के साथ शेयर करें।\n"
             f"👍 पसंद आए तो Like करें। 🔔 {follow} करें।\n\n"
             f"⚠️ महत्वपूर्ण सूचना: यह किसी सरकारी विभाग का आधिकारिक {place} नहीं है। जानकारी केवल जन-जागरूकता के लिए है। "
             "आवेदन से पहले सरकारी वेबसाइट पर नियम और फीस जरूर जाँचें।\n"
             "ℹ️ आवाज़ और एनिमेशन AI/कंप्यूटर की मदद से बने हैं। जानकारी आधिकारिक सरकारी स्रोतों से ली गई है।\n\n"
             f"{tags}\n")
    return body

# ---------- મુખ્ય કામ ----------
async def make_platform(pf, day):
    global SOURCE
    use_platform(pf)
    base = f"{SCRIPT['id']}-{pf}-{day.isoformat()}"
    site = SCRIPT.get("site", "uidai.gov.in")
    D = DESC
    ls = SCRIPT.get("links", [("सरकारी वेबसाइट", "https://uidai.gov.in")])
    links = "\n".join(u if len(ls) == 1 else f"{n}: {u}" for n, u in ls)
    SOURCE = SCRIPT.get("source", f"सरकारी स्रोत: {site}")
    notice = adapt(f"यह चैनल किसी सरकारी संस्था का नहीं है। यह जानकारी {hi_date(day)} तक की है। "
                   f"फीस और नियम बदल सकते हैं, इसलिए आवेदन से पहले {site} पर ज़रूर जाँच लें।")
    topics = SCRIPT["topics"]
    full = [mk("जानिए", FULL_HOOK, FULL_HOOK_SHOWN, None, SCRIPT["title"], 0, 0, 1, "wave", hook=True),
            mk("स्वागत", SCRIPT["intro"], SCRIPT["intro_shown"], None, SCRIPT["title"], 0, 0, 1, "wave")]
    marks = [("परिचय", 0)]
    for i in range(len(topics)):
        marks.append((topics[i]["name"], len(full)))
        full += topic_scenes(i)
    full += [mk("ज़रूरी सूचना", notice, f"जानकारी {hi_date(day)} तक की\nफीस और नियम बदल सकते हैं", None, "ज़रूरी सूचना", 4, 0, 1),
             mk("समापन", SCRIPT["outro"], "धन्यवाद! चैनल से जुड़े रहें\nअगला वीडियो जल्द आएगा", None, "धन्यवाद", 0, 0, 1, "thumb")]
    used = sorted({sg["photo"] for sg in full if sg["photo"]} | {p[2] for ad in ADS for p in ad["points"] if p[2]})
    miss = [k for k in used if get_photo(k) is None and ORIG.get(k, ("", "", "", ""))[3] != "auto"]
    print(f"\n==================== {pf.upper()} ({CUR['name']}) ====================")
    print(f"🖼️ ફોટા: {len(used) - len(miss)}/{len(used)} મળ્યા." + (f"\n   ન મળ્યા (સાદું કાર્ડ આવશે): {', '.join(miss)}\n   પહેલા ભાગ 6B Run કરીને ફોટા ઉમેરો." if miss else ""))
    if PREVIEW:
        await render(full[:4], CUR["full_mode"], base + "-preview", day)
        return
    if MAKE_FULL:
        print(f"🎬 પૂરો વિડિયો: {len(full)} સીન")
        p, s, starts = await render(full, CUR["full_mode"], base, day, thumb=True)
        print(f"✅ પૂરો વિડિયો: {s / 60:.1f} મિનિટ")
        chap = "\n".join(f"{'0:00' if ix == 0 else fmt(starts[ix])} {nm}" for nm, ix in marks if ix < len(starts)) if pf == "youtube" else ""
        desc = build_desc("full", D.get("headline", SCRIPT["title"]), D.get("lead", ""), D.get("points") or [t["name"] for t in topics], chap, links, D)
        txt = (f"TITLE:\n{SCRIPT['yt_title']}\n\nDESCRIPTION:\n{desc}\nTAGS:\n{SCRIPT['tags']}\n\nઅપલોડ વખતે: 'No, it's not made for kids' પસંદ કરો.\n"
               if pf == "youtube" else "FACEBOOK POST:\n" + desc)
        (OUT/f"{base}-{pf}.txt").write_text(txt, encoding="utf-8")
        print(txt)
    if MAKE_ADS:
        caps = []
        SOURCE = f"पूरा वीडियो: {CUR['name']}"
        for idx, ad in enumerate(ADS[:2]):
            print(f"📣 જાહેરાત-સ્ટોરી {idx + 1}: {ad['title']}")
            p, s, _ = await render(ad_scenes(ad, idx), "story", f"{base}-ad{idx + 1}", day)
            print(f"✅ જાહેરાત {idx + 1}: {s:.0f} સેકન્ડ")
            d = build_desc("ad", f"{ad['title']} | {SCRIPT['short']}", ad["hook"], [pt[1].split("\n")[0] for pt in ad["points"]], "", links, D,
                           " #Shorts" if pf == "youtube" else "")
            caps.append(f"AD {idx + 1}\n" + (f"TITLE:\n{ad['title']} | {SCRIPT['short']} #Shorts\n\nDESCRIPTION:\n{d}" if pf == "youtube" else f"REEL CAPTION:\n{d}"))
        (OUT/f"{base}-ads-{pf}.txt").write_text("\n\n".join(caps), encoding="utf-8")
        print("\n\n".join(caps))

async def run_all():
    try:
        day = today()
        for pf in RUN:
            await make_platform(pf, day)
        print("\n🎉 બધું તૈયાર: Drive → sarkari-channel → output (વિડિયો + .txt વિગતો).")
    except Stop as e:
        print("❌", e)

print("✅ સેલ A તૈયાર. હવે સેલ B (ટૉપિક) Run કરો.")