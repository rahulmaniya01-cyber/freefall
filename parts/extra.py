# ===== વધારાના ફોટો-key + ઓટો-ફોટા (ઇન્ફોગ્રાફિક) + લોગો/બેનર =====
import colorsys

ORIG.update({
"up_portal": ("यूपीएससी ऑनलाइन पोर्टल", "screenshot of upsconline.nic.in home page", "upsconline.nic.in", "opt"),
"up_notice": ("अधिसूचना (नोटिस)", "UPSC examination notice PDF first page screenshot", "UPSC notice PDF", "opt"),
"rbi_portal": ("आरबीआई भर्ती पोर्टल", "screenshot of opportunities.rbi.org.in home page", "opportunities.rbi.org.in", "opt"),
"job_photo_sign": ("फ़ोटो और हस्ताक्षर", "sample photo and signature upload boxes of an online form", "sample photo signature upload", "opt"),
})
ALIASES.update({"up_notice": ["up_portal"], "rbi_portal": ["up_portal"], "job_photo_sign": ["up_portal"]})


# ---------- લોગો / બેનર: પ્લેટફોર્મના ફોલ્ડરમાં ન હોય તો brand ફોલ્ડરમાંથી ----------
def get_logo():
    for folder in (BRAND, BASE/"brand"):
        im = _load(folder, "logo")
        if im is not None:
            return im
    return None


def get_banner():
    for folder in (BRAND, BASE/"brand"):
        im = _load(folder, "banner")
        if im is not None:
            return im
    return None


# ---------- ઓટો-ફોટા: દરેક સીનના લખાણ પરથી ચિત્ર + મથાળું ----------
_CUR = {"sg": None, "L": None}
NAVY, GOLD, GREEN, REDC = (35, 30, 80), (255, 200, 40), (30, 160, 90), (220, 45, 60)


def pick_icon(sg, label, text):
    t = (text + " " + str(label)).lower()
    first = text.strip().split("\n")[0]
    m = re.match(r"\s*([1-9])[.)]", first)
    if m:
        return "step", m.group(1)
    def has(*ws):
        return any(w.lower() in t for w in ws)
    if has("सावधान", "ठगी", "फर्जी", "नकली", "धोखा", "1930", "साइबर", "fraud"):
        return "warn", ""
    if has("otp", "ओटीपी", "मोबाइल", "फोन", "संपर्क"):
        return "phone", ""
    if has("फीस", "शुल्क", "रुपये", "₹", "भुगतान"):
        return "rupee", ""
    if has("पद", "भरती", "भर्ती", "nda", "cds", "rbi", "नौकरी", "अधिकारी", "परीक्षा", "ग्रेड"):
        return "star", ""
    if has("तिथि", "तारीख", "दिसंबर", "जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "अंतिम", "आखिरी", "समय", "सोमवार"):
        return "calendar", ""
    if has(".in", ".gov", "वेबसाइट", "पोर्टल", "ऑनलाइन", "लॉगिन", "पंजीकरण", "ऐप", "app"):
        return "browser", ""
    if has("दस्तावेज", "प्रमाण", "कार्ड", "मार्कशीट", "अधिसूचना", "नोटिस", "पात्रता", "योग्यता", "फॉर्म", "फोटो", "हस्ताक्षर", "पीडीएफ", "pdf"):
        return "doc", ""
    if has("सुरक्षा", "गोपनीय", "सुरक्षित"):
        return "shield", ""
    return "check", ""


def _star(c, r, pts=5):
    out = []
    for i in range(pts * 2):
        a = -math.pi / 2 + i * math.pi / pts
        rr = r if i % 2 == 0 else r * 0.45
        out.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a)))
    return out


def draw_icon(kind, num, acc, S=480):
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((6, 14, S - 2, S), fill=(0, 0, 0, 40))
    d.ellipse((0, 0, S - 8, S - 8), fill=(255, 255, 255, 255), outline=acc, width=14)
    w = 12
    if kind == "calendar":
        d.rounded_rectangle((110, 130, 370, 370), 28, fill="white", outline=NAVY, width=w)
        d.rounded_rectangle((110, 130, 370, 215), 28, fill=acc, outline=NAVY, width=w)
        d.rectangle((122, 185, 358, 215), fill=acc)
        for x in (165, 295):
            d.rounded_rectangle((x, 100, x + 22, 160), 10, fill=NAVY)
        for r_ in range(3):
            for c_ in range(3):
                x0, y0 = 150 + c_ * 70, 245 + r_ * 38
                if (r_, c_) == (1, 2):
                    d.ellipse((x0 - 8, y0 - 14, x0 + 40, y0 + 34), fill=REDC)
                else:
                    d.rounded_rectangle((x0, y0, x0 + 30, y0 + 20), 5, fill=(190, 195, 215))
    elif kind == "doc":
        d.polygon([(140, 80), (300, 80), (350, 130), (350, 390), (140, 390)], fill="white", outline=NAVY)
        d.line([(140, 80), (300, 80), (350, 130), (350, 390), (140, 390), (140, 80)], fill=NAVY, width=w, joint="curve")
        d.polygon([(300, 80), (300, 130), (350, 130)], fill=(205, 210, 230), outline=NAVY)
        for y in (180, 225, 270):
            d.rounded_rectangle((175, y, 315 if y != 270 else 260, y + 18), 8, fill=(190, 195, 215))
        d.ellipse((250, 290, 390, 430), fill=GREEN, outline="white", width=8)
        d.line([(285, 362), (318, 395), (360, 330)], fill="white", width=20, joint="curve")
    elif kind == "warn":
        d.polygon([(240, 80), (410, 375), (70, 375)], fill=GOLD)
        d.line([(240, 80), (410, 375), (70, 375), (240, 80)], fill=NAVY, width=16, joint="curve")
        d.rounded_rectangle((224, 175, 256, 300), 14, fill=NAVY)
        d.ellipse((222, 322, 258, 358), fill=NAVY)
    elif kind == "phone":
        d.rounded_rectangle((160, 60, 320, 420), 38, fill=NAVY)
        d.rounded_rectangle((176, 105, 304, 375), 14, fill="white")
        d.rounded_rectangle((222, 78, 258, 90), 6, fill=(120, 120, 150))
        d.rounded_rectangle((190, 130, 290, 190), 16, fill=acc)
        for i in range(4):
            d.ellipse((194 + i * 26, 275, 212 + i * 26, 293), fill=NAVY)
        d.ellipse((222, 388, 258, 410), outline=(120, 120, 150), width=4)
    elif kind == "rupee":
        d.ellipse((90, 90, 390, 390), fill=GOLD, outline=NAVY, width=w)
        d.ellipse((125, 125, 355, 355), outline=(200, 140, 10), width=6)
        f = font(LAT, 190)
        d.text((240, 252), "₹", font=f, fill=NAVY, anchor="mm")
    elif kind == "star":
        d.polygon(_star((240, 255), 170), fill=GOLD)
        d.line(_star((240, 255), 170) + [_star((240, 255), 170)[0]], fill=NAVY, width=14, joint="curve")
        d.ellipse((200, 215, 280, 295), fill=acc, outline=NAVY, width=8)
    elif kind == "browser":
        d.rounded_rectangle((60, 105, 420, 375), 24, fill="white", outline=NAVY, width=w)
        d.rounded_rectangle((60, 105, 420, 170), 24, fill=acc, outline=NAVY, width=w)
        d.rectangle((72, 140, 408, 170), fill=acc)
        for i in range(3):
            d.ellipse((85 + i * 28, 128, 101 + i * 28, 144), fill="white")
        d.rounded_rectangle((185, 122, 395, 152), 12, fill="white")
        for y, ww in ((205, 300), (245, 240), (285, 270)):
            d.rounded_rectangle((95, y, 95 + ww, y + 18), 8, fill=(190, 195, 215))
        d.polygon([(300, 270), (300, 365), (325, 342), (345, 385), (368, 375), (348, 333), (382, 330)], fill=NAVY, outline="white")
    elif kind == "shield":
        pts = [(240, 70), (390, 125), (378, 275), (240, 410), (102, 275), (90, 125)]
        d.polygon(pts, fill=acc)
        d.line(pts + [pts[0]], fill=NAVY, width=14, joint="curve")
        d.line([(165, 245), (222, 305), (325, 185)], fill="white", width=30, joint="curve")
    elif kind == "step":
        d.ellipse((70, 70, 410, 410), fill=acc, outline=NAVY, width=w)
        d.text((240, 250), num, font=font(LAT, 230), fill="white", anchor="mm", stroke_width=6, stroke_fill=NAVY)
    else:
        d.rounded_rectangle((95, 95, 385, 385), 50, fill=GREEN, outline=NAVY, width=w)
        d.line([(155, 250), (225, 320), (335, 170)], fill="white", width=34, joint="curve")
    return im


def auto_visual(sg, L, label):
    x, y, w, h = L["photo"]
    W = 900
    H = max(380, min(int(W * h / w), 900))
    th = THEMES[(int(sg.get("theme", 0)) + THEME_SHIFT) % len(THEMES)]
    acc, light = th[1], tint(th[0], 0.90)
    im = Image.new("RGB", (W, H), light)
    d = ImageDraw.Draw(im)
    d.ellipse((-120, -120, 260, 260), fill=tint(th[0], 0.80))
    d.ellipse((W - 260, H - 260, W + 120, H + 120), fill=tint(th[1], 0.82))
    d.rounded_rectangle((14, 14, W - 15, H - 15), 34, outline=acc, width=8)
    text = str(sg.get("shown") or label)
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()] or [str(label)]
    kind, num = pick_icon(sg, label, text)
    horizontal = W / H > 1.5
    if horizontal:
        s = int(H * 0.70)
        ix, iy = 50, (H - s) // 2
        tx0, tx1 = ix + s + 40, W - 50
    else:
        s = int(H * 0.40)
        ix, iy = (W - s) // 2, 40
        tx0, tx1 = 50, W - 50
    im.paste(draw_icon(kind, num, acc).resize((s, s), Image.LANCZOS), (ix, iy), draw_icon(kind, num, acc).resize((s, s), Image.LANCZOS))
    ty0 = 40 if horizontal else iy + s + 20
    ty1 = H - 40
    avail_w, avail_h = tx1 - tx0, ty1 - ty0
    head, rest = lines[0], lines[1:]
    chosen = None
    for size in range(80, 27, -4):
        hl = wrap(head, size, avail_w)
        rl = []
        for r_ in rest:
            rl += wrap(r_, int(size * 0.62), avail_w)
        tot = len(hl) * int(size * 1.3) + (len(rl) * int(size * 0.62 * 1.35) + 14 if rl else 0)
        if tot <= avail_h and len(hl) <= 3:
            chosen = (size, hl, rl, tot)
            break
    if chosen is None:
        size = 28
        hl, rl = wrap(head, size, avail_w)[:3], []
        chosen = (size, hl, rl, len(hl) * int(size * 1.3))
    size, hl, rl, tot = chosen
    cy = ty0 + max(0, (avail_h - tot) // 2)
    cx = (tx0 + tx1) / 2
    for ln in hl:
        cy += int(size * 1.3)
        put(d, cx, cy - int(size * 0.28), ln, size, NAVY, center=True)
    cy += 14 if rl else 0
    ss = int(size * 0.62)
    for ln in rl:
        cy += int(ss * 1.35)
        col = RED_ if re.search(r"\d", ln) else (70, 60, 110)
        put(d, cx, cy - int(ss * 0.28), ln, ss, col, center=True)
    return im


# ---------- વૈકલ્પિક: AI થી ચિત્ર (ફક્ત સલામત વિષયો માટે; AI_IMAGES=1 હોય તો) ----------
AI_SAFE = {"center", "docs_original", "new_home", "parents_child", "child_biometric", "scam_warning",
           "phone_number", "otp_face", "minor_pan", "receipt_warning"}
_AI = {"off": os.environ.get("AI_IMAGES", "0") != "1" or not os.environ.get("GEMINI_API_KEY"), "model": None}


def ai_image(key):
    if _AI["off"] or key not in AI_SAFE or key not in ORIG:
        return None
    desc = ORIG[key][1]
    cp = WORK/f"ai-{hashlib.md5(('v1|' + desc).encode()).hexdigest()}.png"
    if cp.exists():
        return Image.open(cp).convert("RGB")
    try:
        import content
        apikey = os.environ["GEMINI_API_KEY"]
        if _AI["model"] is None:
            ms = [m for m in content.list_models(apikey) if "image" in m and "flash" in m]
            ms.sort(key=lambda m: ("preview" in m, m))
            _AI["model"] = ms[0] if ms else ""
        if not _AI["model"]:
            raise RuntimeError("image model નથી")
        prompt = ("Flat, friendly cartoon illustration for an Indian public-information video. No text, no letters, "
                  "no logos, no real people, no official documents. Scene: " + desc)
        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{_AI['model']}:generateContent",
                          headers={"x-goog-api-key": apikey, "Content-Type": "application/json"},
                          json={"contents": [{"parts": [{"text": prompt}]}],
                                "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]}}, timeout=180)
        if not r.ok:
            raise RuntimeError(f"HTTP {r.status_code}")
        for p in r.json()["candidates"][0]["content"]["parts"]:
            inl = p.get("inlineData") or p.get("inline_data")
            if inl:
                raw = base64.b64decode(inl["data"])
                cp.write_bytes(raw)
                return Image.open(io.BytesIO(raw)).convert("RGB")
        raise RuntimeError("ચિત્ર મળ્યું નહીં")
    except Exception as e:
        print("⚠️ AI ચિત્ર ન બન્યું, લખાણ-ચિત્ર વાપરું છું:", str(e)[:100])
        _AI["off"] = True
        return None


_photo_prep0 = photo_prep
_placeholder0 = placeholder


def photo_prep(sg, L):
    _CUR["sg"], _CUR["L"] = sg, L
    return _photo_prep0(sg, L)


def placeholder(label):
    sg, L = _CUR["sg"], _CUR["L"]
    if sg is None or L is None:
        return _placeholder0(label)
    try:
        im = ai_image(sg.get("photo")) if sg.get("photo") else None
        return im if im is not None else auto_visual(sg, L, label)
    except Exception as e:
        print("⚠️ ઓટો-ફોટો ન બન્યો:", repr(e)[:120])
        return _placeholder0(label)


print("✅ વધારાના ફોટો-key અને ઓટો-ફોટા તૈયાર")
