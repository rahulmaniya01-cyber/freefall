# ===== ભાગ 3A (ફાઇનલ): ડિઝાઇન + રંગીન ટાઇપિંગ + ફોટા + ફ્રેમ =====
import unicodedata
assert "get_photo" in globals() and "circle_crop" in globals(), "પહેલા ભાગ 1 અને 2 Run કરો."

THEME_SHIFT = 0
CARD_TEXT = "shown"       # "shown" = સ્ક્રીન પર હિન્દી+English લખાણ | "spoken" = જે બોલાય તે જ લખાય
KEY_VOL, WHOOSH_VOL, PAPER_VOL, DING_VOL = 0.07, 0.22, 0.28, 0.05
BOLD = 1
HILITE_BG = True
HOOK_TEXTS = set()
STYLE = {"normal": {"rate": "+45%", "pitch": "+0Hz"}, "hook": {"rate": "+55%", "pitch": "+5Hz"}}

THEMES = [((255, 140, 66), (214, 62, 110)), ((70, 130, 235), (60, 60, 170)), ((40, 170, 120), (20, 100, 110)),
          ((150, 90, 220), (80, 50, 160)), ((240, 170, 40), (210, 90, 50))]
CHIP = {"स्वागत": (230, 60, 60), "परिचय": (60, 110, 220), "क्या है?": (60, 110, 220), "दस्तावेज़": (40, 150, 90),
        "स्टेप": (150, 80, 210), "फीस": (200, 120, 20), "कहाँ जाएँ?": (40, 100, 160), "सावधानी": (220, 40, 40),
        "सारांश": (30, 130, 130), "ज़रूरी सूचना": (200, 120, 20), "समापन": (230, 60, 60),
        "टिप": (40, 150, 90), "जानिए": (230, 60, 60), "ध्यान रखें": (220, 40, 40)}
LAYOUTS = {
    "wide": dict(W=1280, H=720, av=(170, 395, 250), eq=(170, 612, 240, 50), title=(810, 92, 860, 2, 42), dots=(810, 632),
                 card=(335, 232, 500, 390), photo=(855, 232, 405, 390)),
    "tall": dict(W=720, H=1280, av=(125, 1118, 170), eq=(430, 1118, 380, 100), title=(360, 122, 650, 2, 50), dots=(360, 100),
                 card=(35, 290, 650, 360), photo=(35, 662, 650, 326)),
    "story": dict(W=720, H=1280, av=(105, 1135, 150), eq=(400, 1135, 420, 90), title=(360, 122, 650, 2, 50), dots=(360, 100),
                  card=(35, 290, 650, 430), photo=(35, 742, 650, 310))}
BG, AV = {}, {}

def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)

def background(theme, L, day_text):
    logo = get_logo()
    th = (theme + THEME_SHIFT) % len(THEMES)
    key = (th, L["W"], day_text, SOURCE, logo is not None)
    if key in BG:
        return BG[key]
    W, H = L["W"], L["H"]
    top, low = THEMES[th]
    k = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array(top)[None, None, :] * (1 - k) + np.array(low)[None, None, :] * k).repeat(W, 1)
    img = Image.fromarray(arr.astype(np.uint8))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for fx, fy, fr, a in ((0.12, 0.22, 0.22, 38), (0.9, 0.5, 0.28, 30), (0.15, 0.8, 0.26, 30)):
        r, cx, cy = int(fr * min(W, H) * 1.3), int(fx * W), int(fy * H)
        od.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, a))
    img.paste(ov, (0, 0), ov)
    img = img.convert("RGB")
    d = ImageDraw.Draw(img)
    x0 = 24
    if logo is not None:
        d.ellipse((x0 - 3, 19, x0 + 57, 79), fill=(255, 255, 255))
        lg = circle_crop(logo, 54)
        img.paste(lg, (x0, 22), lg)
        x0 += 72
    chip = int(tw(CHANNEL, 24)) + 32
    d.rounded_rectangle((x0, 22, x0 + chip, 76), 22, fill=(230, 50, 40), outline=(255, 255, 255), width=3)
    put(d, x0 + chip / 2, 58, CHANNEL, 24, (255, 255, 255), center=True)
    cw = int(tw(day_text, 22)) + 28
    d.rounded_rectangle((W - 24 - cw, 22, W - 24, 76), 22, fill=(255, 255, 255))
    put(d, W - 24 - cw / 2, 57, day_text, 22, (40, 30, 70), center=True)
    d.rectangle((0, H - 70, W, H), fill=(20, 16, 40))
    put(d, W / 2, H - 42, SOURCE, 24, (255, 255, 255), center=True)
    put(d, W / 2, H - 14, "अर्ज़ी से पहले आधिकारिक वेबसाइट ज़रूर जाँचें", 20, (255, 214, 110), center=True)
    BG[key] = img
    return img

def make_title(text, w, ml, size):
    lines = wrap(text, size, w)
    while len(lines) > ml and size > 28:
        size -= 3
        lines = wrap(text, size, w)
    lh = int(size * 1.3)
    img = Image.new("RGBA", (w + 20, lh * len(lines) + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, ln in enumerate(lines):
        put(d, (w + 20) / 2, 10 + lh * i + int(size * 0.98), ln, size, (255, 228, 70), 7, center=True)
    return img

def clusters(s):
    out = []
    for ch in s:
        if out and (unicodedata.category(ch) in ("Mn", "Mc") or out[-1].endswith("\u094d") or ch == "\u200d" or out[-1].endswith("\u200d")):
            out[-1] += ch
        else:
            out.append(ch)
    return out

def split_path(shown):
    """shown માં 'પોર્ટલ → લૉગિન → ફૉર્મ' જેવી લીટી હોય તો તેને રસ્તાની પટ્ટી તરીકે અલગ કરે."""
    lines = str(shown).replace("->", "→").split("\n")
    path, rest = None, []
    for ln in lines:
        if "→" in ln and path is None:
            path = [x.strip() for x in ln.split("→") if x.strip()][:4]
        else:
            rest.append(ln)
    return "\n".join(rest).strip(), (path if path and len(path) >= 2 else None)

def summary_items(sg):
    if sg.get("label") != "सारांश":
        return None
    body = split_path(sg.get("shown", ""))[0]
    its = [re.sub(r"^[\s•·\-–*✔✅✓]+", "", ln).strip() for ln in body.split("\n")]
    its = [x for x in its if x][:5]
    return its if len(its) >= 2 else None

def card_text(sg):
    if summary_items(sg):
        return "ये बातें याद रखें"
    if CARD_TEXT == "spoken" and sg["label"] not in ("सारांश", "स्वागत"):
        return re.sub(r"\s+", " ", str(sg["spoken"])).strip()
    return split_path(sg["shown"])[0] or str(sg["shown"])

def checklist_img(items, theme, w, h):
    W_ = 900
    H_ = max(420, min(int(W_ * h / w), 900))
    th = THEMES[(int(theme) + THEME_SHIFT) % len(THEMES)]
    im = Image.new("RGB", (W_, H_), tint(th[0], 0.90))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((14, 14, W_ - 15, H_ - 15), 34, outline=th[1], width=8)
    n = len(items)
    size = 72
    while size > 26:
        lines = [wrap(t, size, W_ - 230) for t in items]
        if sum(max(1, len(x)) for x in lines) * size * 1.35 + n * 26 < H_ - 70:
            break
        size -= 4
    lines = [wrap(t, size, W_ - 230) for t in items]
    tot = sum(max(1, len(x)) for x in lines) * size * 1.35 + n * 26
    y = (H_ - tot) / 2 + 10
    for ls in lines:
        hh = max(1, len(ls)) * size * 1.35
        cy = y + hh / 2
        r = int(size * 0.6)
        d.ellipse((60, cy - r, 60 + 2 * r, cy + r), fill=(30, 160, 90), outline=(20, 30, 90), width=4)
        d.line([(60 + r * 0.55, cy), (60 + r * 0.92, cy + r * 0.38), (60 + r * 1.5, cy - r * 0.45)], fill="white", width=max(5, r // 4), joint="curve")
        for j, ln in enumerate(ls):
            put(d, 60 + 2 * r + 28, y + size * 0.98 + j * size * 1.35, ln, size, (35, 30, 60))
        y += hh + 26
    return im

def draw_path_pill(img, cx, cy, path, maxw):
    size = 26
    while size > 16:
        tot = sum(tw(x, size) for x in path) + 44 * (len(path) - 1) + 40
        if tot <= maxw:
            break
        size -= 2
    tot = sum(tw(x, size) for x in path) + 44 * (len(path) - 1) + 40
    ov = Image.new("RGBA", (int(tot) + 8, 64), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rounded_rectangle((2, 4, tot + 2, 58), 27, fill=(25, 25, 70, 255), outline=(255, 214, 70, 255), width=3)
    x = 22
    for i, seg in enumerate(path):
        put(od, x, 41, seg, size, (255, 255, 255))
        x += tw(seg, size)
        if i < len(path) - 1:
            ax = x + 22
            od.polygon([(ax - 8, 33), (ax + 4, 33), (ax + 4, 27), (ax + 16, 41), (ax + 4, 55), (ax + 4, 49), (ax - 8, 49)], fill=(255, 214, 70, 255))
            x += 44
    img.paste(ov, (int(cx - ov.width / 2), int(cy - 32)), ov)

def draw_part_pill(img, cx, a, b):
    d = ImageDraw.Draw(img)
    t = f"भाग {a}/{b}"
    w = int(tw(t, 24)) + 36
    d.rounded_rectangle((cx - w / 2, 22, cx + w / 2, 76), 22, fill=(25, 25, 70), outline=(255, 214, 70), width=3)
    put(d, cx, 58, t, 24, (255, 255, 255), center=True)

def card_layout(label, text, w, maxh, force_h=None, size0=40):
    items = str(text).split("\n")
    is_list = len(items) > 1

    def build(sz):
        out = []
        for j, it in enumerate(items):
            for ln in wrap(it, sz, w - 90):
                out.append((ln, "h" if (is_list and j == 0) else "i"))
        return out
    size = size0
    lines = build(size)
    while len(lines) * int(size * 1.38) > maxh - 120 and size > 20:
        size -= 2
        lines = build(size)
    lh = int(size * 1.38)
    h = max(lh * len(lines) + 120, force_h or 0)
    base = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(base)
    d.rounded_rectangle((0, 28, w - 1, h - 1), 34, fill=(255, 255, 255, 245), outline=(40, 30, 60, 255), width=5)
    col = CHIP.get(label) or CHIP.get(label.split()[0], (60, 60, 60))
    cw = int(tw(label, 34)) + 60
    d.rounded_rectangle((28, 0, 28 + cw, 58), 29, fill=col + (255,), outline=(40, 30, 60, 255), width=4)
    put(d, 28 + cw / 2, 42, label, 34, (255, 255, 255), center=True)
    rows = []
    for i, (ln, kind) in enumerate(lines):
        rows.append({"cl": clusters(ln), "x": (w - tw(ln, size)) / 2 if kind == "h" and is_list else 44,
                     "y": 100 + lh * i + int(size * 0.95), "col": (200, 40, 70) if (kind == "h" and is_list) else (35, 30, 60)})
    flat = [c for r in rows for c in r["cl"]]
    return {"base": base, "rows": rows, "size": size, "flat": flat, "total": max(1, len(flat)), "w": w, "h": h}


CAPTIONS = os.environ.get("CAPTIONS", "1") != "0"   # 1 = જે બોલાય તે બધું સ્ક્રીન પર લખાય

def split_caption(text):
    t = re.sub(r"\s+", " ", str(text)).strip()
    sents = [x.strip() for x in re.split(r"(?<=[।.!?])\s+", t) if x.strip()]
    out = []

    def fits(x):
        return len(x.split()) <= 9 and len(x) <= 58

    def hard(words):
        n = max(1, math.ceil(len(words) / 8))
        sz = math.ceil(len(words) / n)
        return [" ".join(words[k:k + sz]) for k in range(0, len(words), sz)]
    for sn in sents:
        if fits(sn):
            out.append(sn)
            continue
        parts = [x.strip() for x in re.split(r"(?<=[,;:])\s+", sn) if x.strip()]
        cur = ""
        for pt in parts:
            if not fits(pt):
                if cur:
                    out.append(cur)
                    cur = ""
                out.extend(hard(pt.split()))
                continue
            if cur and not fits(cur + " " + pt):
                out.append(cur)
                cur = pt
            else:
                cur = (cur + " " + pt).strip()
        if cur:
            out.append(cur)
    merged = []
    for c in out:
        if merged and len(c.split()) < 3 and fits(merged[-1] + " " + c):
            merged[-1] += " " + c
        else:
            merged.append(c)
    return merged or [t]

def multi_card(label, chunks, w, maxh):
    first = [card_layout(label, c, w, maxh, size0=50) for c in chunks]
    fh = max(c["h"] for c in first)
    size = min(c["size"] for c in first)
    cards = [card_layout(label, c, w, maxh, force_h=fh, size0=50) for c in chunks]
    if any(c["size"] != size for c in cards):
        pass
    starts, acc = [], 0
    for c in cards:
        starts.append(acc)
        acc += c["total"]
    return {"chunks": cards, "starts": starts, "flat": [x for c in cards for x in c["flat"]],
            "total": max(1, acc), "w": w, "h": fh, "size": size, "rows": [], "base": cards[0]["base"]}

# ---------- રંગીન ટાઇપિંગ ----------
RED_ = (205, 25, 45)
HILITE = [("पैन", (30, 90, 210)), ("आधार", (214, 80, 20)), ("पासपोर्ट", (25, 60, 140)),
          ("वोटर", (125, 60, 185)), ("ड्राइविंग", (0, 125, 125)), ("लाइसेंस", (0, 125, 125)), ("राशन", (150, 100, 0)),
          ("पासबुक", (0, 110, 160)), ("बिजली", (180, 120, 0)), ("प्रमाणपत्र", (0, 140, 75)), ("शपथपत्र", (0, 140, 75)),
          ("राजपत्र", (0, 140, 75)), ("गज़ट", (0, 140, 75)), ("डिजिलॉकर", (30, 90, 210)), ("मोबाइल", (0, 110, 160)),
          ("ऐप", (30, 90, 210)), ("रुपये", RED_), ("फीस", RED_), ("तत्काल", RED_), ("मुफ़्त", (0, 150, 60)), ("निःशुल्क", (0, 150, 60)),
          ("सावधान", RED_), ("ओटीपी", RED_), ("OTP", RED_), ("नकली", RED_), ("Aadhaar", (214, 80, 20)), ("Free", (0, 150, 60))]
# નવો શબ્દ રંગવો હોય તો ઉપરની યાદીમાં ("શબ્દ", (લાલ, લીલો, વાદળી)) ઉમેરો

def tint(c, k=0.86):
    return tuple(int(255 * k + x * (1 - k)) for x in c)

def hl_style(tok):
    t = re.sub(r"[।,.:;!?()\"'“”]+$|^[(\"'“”]+", "", tok)
    if re.search(r"\d", t):
        return RED_
    for key, col in HILITE:
        if key in t:
            return col
    return None

def draw_hl(d, x, y, s, size, col):
    cur = x
    for part in re.split(r"(\s+)", s):
        if not part:
            continue
        if part.isspace():
            cur += tw(" ", size) * len(part)
            continue
        w = tw(part, size)
        c = hl_style(part)
        if c:
            if HILITE_BG:
                d.rounded_rectangle((cur - 4, y - int(size * 0.88), cur + w + 4, y + int(size * 0.28)), 8, fill=tint(c))
            for dx in range(BOLD + 1):
                put(d, cur + dx * 0.9, y, part, size, c)
        else:
            put(d, cur, y, part, size, col)
        cur += w
    return cur

def card_frame(cl, n, t):
    if cl.get("chunks"):
        j = 0
        for k, s0 in enumerate(cl["starts"]):
            if n - 1 >= s0:
                j = k
        return card_frame(cl["chunks"][j], max(0, n - cl["starts"][j]), t)
    img = cl["base"].copy()
    d = ImageDraw.Draw(img)
    left, last = n, None
    for r in cl["rows"]:
        if left <= 0:
            break
        k = min(left, len(r["cl"]))
        xe = draw_hl(d, r["x"], r["y"], "".join(r["cl"][:k]), cl["size"], r["col"])
        left -= k
        last = (r, xe)
    if last and (n < cl["total"] or int(t * 3) % 2 == 0):
        r, xe = last
        cx = xe + 4
        d.rectangle((cx, r["y"] - int(cl["size"] * 0.85), cx + 4, r["y"] + int(cl["size"] * 0.1)), fill=(35, 60, 200))
    return img

# ---------- ફોટા ----------
def collage2(parts, show):
    n = len(parts)
    cols = 1 if n == 1 else (2 if n <= 4 else 3)
    rows = (n + cols - 1) // cols
    W_, H_ = 900, 640
    cw, ch = W_ // cols, H_ // rows
    out = Image.new("RGB", (W_, H_), (255, 255, 255))
    d = ImageDraw.Draw(out)
    for i, (im, lab) in enumerate(parts[:show]):
        x, y = (i % cols) * cw, (i // cols) * ch
        capH = 46 if lab else 0
        t = im.copy()
        t.thumbnail((cw - 24, ch - 24 - capH), Image.LANCZOS)
        ox = x + (cw - t.width) // 2
        oy = y + 10 + ((ch - 20 - capH) - t.height) // 2
        out.paste(t, (ox, oy))
        d.rectangle((ox - 1, oy - 1, ox + t.width, oy + t.height), outline=(180, 180, 195), width=2)
        if lab:
            put(d, x + cw / 2, y + ch - 14, lab, 30, (40, 30, 70), center=True)
    return out

def photo_source(key, _seen=()):
    im = _load(LIB, key)
    if im is not None:
        return ("img", im)
    for k in ALIASES.get(key, []):
        if k not in _seen:
            s = photo_source(k, _seen + (key,))
            if s:
                return s
    parts = []
    for k, lab in COMPOSITES.get(key, []):
        if k not in _seen:
            s = photo_source(k, _seen + (key,))
            if s and s[0] == "img":
                parts.append((s[1], lab))
    return ("parts", parts) if parts else None

def photo_prep(sg, L):
    key = sg.get("photo")
    x, y, w, h = L["photo"]
    src = photo_source(key) if key else None
    cap, frames_full = "नमूना चित्र", None
    chk = summary_items(sg)
    if chk:
        big, cap = checklist_img(chk, sg.get("theme", 0), w, h), ""
    elif not key:
        big, cap = (get_banner() or placeholder(CHANNEL)), ""
    elif src is None:
        big, cap = placeholder(ORIG.get(key, (key,))[0]), ""
    elif src[0] == "img":
        big = src[1]
    else:
        frames_full = [collage2(src[1], k) for k in range(1, len(src[1]) + 1)]
        big = frames_full[-1]
    pad, capH = 12, (30 if cap else 0)
    s = min((w - 2 * pad - 8) / big.width, (h - 2 * pad - capH - 8) / big.height)
    iw, ih = max(1, int(big.width * s)), max(1, int(big.height * s))
    if frames_full:
        kind, frames, bigsrc = "seq", [f.resize((iw, ih), Image.LANCZOS) for f in frames_full], None
    else:
        kind, frames, bigsrc = "kb", None, big.resize((int(iw * 1.3), int(ih * 1.3)), Image.LANCZOS)
    pw, ph = iw + 2 * pad, ih + 2 * pad + capH
    panel = Image.new("RGBA", (pw + 24, ph + 24), (0, 0, 0, 0))
    shd = Image.new("RGBA", panel.size, (0, 0, 0, 0))
    ImageDraw.Draw(shd).rounded_rectangle((12, 16, pw + 10, ph + 14), 22, fill=(0, 0, 0, 90))
    panel.alpha_composite(shd.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(panel)
    d.rounded_rectangle((6, 6, pw + 5, ph + 5), 20, fill=(255, 255, 255, 255), outline=(40, 30, 60, 255), width=4)
    if cap:
        put(d, 6 + pw / 2, ph - 4, cap, 20, (70, 60, 100), center=True)
    return {"panel": panel, "ix": 6 + pad, "iy": 6 + pad, "iw": iw, "ih": ih, "kind": kind, "frames": frames, "src": bigsrc, "xywh": (x, y, w, h)}

def photo_frame(pp, t, gt):
    p = pp["panel"].copy()
    iw, ih = pp["iw"], pp["ih"]
    if pp["kind"] == "seq":
        inner = pp["frames"][min(len(pp["frames"]) - 1, int(max(0.0, t - 0.3) / 0.9))]
    else:
        z = 1.0 + 0.10 * min(1.0, t / 8.0)
        src = pp["src"]
        sw, sh = src.size
        cw, ch = sw / z, sh / z
        ox = (sw - cw) * (0.5 + 0.35 * math.sin(gt * 0.35))
        oy = (sh - ch) * (0.5 + 0.35 * math.cos(gt * 0.3))
        inner = src.crop((int(ox), int(oy), int(ox + cw), int(oy + ch))).resize((iw, ih), Image.BILINEAR)
    p.paste(inner, (pp["ix"], pp["iy"]))
    return p

def draw_dots(d, cx, y, n, cur):
    if n < 2:
        return
    gap = min(30, int(560 / n))
    x0 = cx - gap * (n - 1) / 2
    for k in range(n):
        r = 9 if k == cur else 6
        d.ellipse((x0 + k * gap - r, y - r, x0 + k * gap + r, y + r), fill=(255, 214, 70) if k == cur else (255, 255, 255))

def avatar_base(dm):
    if dm not in AV:
        logo = get_logo()
        AV[dm] = circle_crop(logo, dm) if logo is not None else fallback_logo(dm)
    return AV[dm]

def draw_avatar(img, L, amp, act, gt):
    cx, cy, dm = L["av"]
    sp = min(1.0, amp * 1.3)
    R = dm / 2
    if act > 0.08:
        m = 110
        c = R + m
        ring = Image.new("RGBA", (dm + 2 * m, dm + 2 * m), (0, 0, 0, 0))
        rd = ImageDraw.Draw(ring)
        for k in range(3):
            ph_ = (gt * 0.9 + k / 3) % 1.0
            rr = R + 10 + ph_ * 70
            a = int(160 * (1 - ph_) * min(1.0, act * 1.8))
            rd.ellipse((c - rr, c - rr, c + rr, c + rr), outline=(255, 226, 90, a), width=5)
        img.paste(ring, (int(cx - c), int(cy - c)), ring)
    sz = int(dm * (1 + 0.035 * sp))
    av = avatar_base(dm)
    av = av if sz == dm else av.resize((sz, sz), Image.BILINEAR)
    av = av.rotate(2.0 * sp * math.sin(gt * 11), resample=Image.BICUBIC)
    by = 5 * math.sin(gt * 2.4) - 7 * sp
    bd = Image.new("RGBA", (sz + 20, sz + 20), (0, 0, 0, 0))
    ImageDraw.Draw(bd).ellipse((0, 0, sz + 19, sz + 19), fill=(255, 255, 255, 255))
    img.paste(bd, (int(cx - sz / 2 - 10), int(cy - sz / 2 - 10 + by)), bd)
    img.paste(av, (int(cx - sz / 2), int(cy - sz / 2 + by)), av)

def draw_eq(d, L, amp, act, gt):
    cx, cy, w, h = L["eq"]
    n = 9
    gap = w / n
    bw = gap * 0.55
    sp = min(1.0, act * 1.4)
    for i in range(n):
        v = 0.12 + 0.88 * sp * (0.5 + 0.5 * math.sin(gt * 9.0 + i * 1.7)) * (0.6 + 0.4 * amp)
        bh = max(6, h * v)
        x0 = cx - w / 2 + i * gap + (gap - bw) / 2
        d.rounded_rectangle((x0, cy + h / 2 - bh, x0 + bw, cy + h / 2), 6, fill=(255, 226, 90) if i % 2 == 0 else (255, 255, 255))

def prepare(sg, L):
    cx, cy, cw, chh = L["card"]
    if CAPTIONS and sg.get("spoken") and not sg.get("nocap"):
        card = multi_card(sg["label"], split_caption(sg["spoken"]), cw, chh)
    else:
        card = card_layout(sg["label"], card_text(sg), cw, chh)
    L2 = L
    if L["W"] == 720:  # ઊભા વિડિયોમાં ફોટો કાર્ડની તરત નીચે અને મોટો
        py = cy + card["h"] + 26
        bottom = L["av"][1] - L["av"][2] // 2 - 22
        L2 = dict(L)
        L2["photo"] = (L["photo"][0], py, L["photo"][2], max(220, bottom - py))
    return {"card": card, "card_xy": (cx, cy), "path": split_path(sg["shown"])[1],
            
            "title": make_title(sg["title"], L["title"][2], L["title"][3], L["title"][4]), "photo": photo_prep(sg, L2)}

def frame(sg, pr, L, i, amp, act, gt, total_t, day_text, cnt):
    W, H = L["W"], L["H"]
    t = i / FPS
    bg = background(sg["theme"], L, day_text)
    img = bg.copy()
    d = ImageDraw.Draw(img)
    tl = pr["title"]
    img.paste(tl, (int(L["title"][0] - tl.width / 2), L["title"][1]), tl)
    draw_dots(d, L["dots"][0], L["dots"][1], sg["n"], sg["si"])
    pt = sg.get("part")
    if pt and pt[1] > 1:
        draw_part_pill(img, W / 2 + (40 if W == 720 else 0), pt[0], pt[1])
    card, (cx, cy) = card_frame(pr["card"], cnt, t), pr["card_xy"]
    slide = int((1 - ease(t / 0.3)) * (W + 40))
    img.paste(card, (cx + slide, cy), card)
    if sg.get("tip"):
        bx, by = cx + pr["card"]["w"] - 56 + slide, cy + 44
        d.ellipse((bx - 40, by - 40, bx + 40, by + 40), fill=(255, 222, 45), outline=(20, 30, 90), width=5)
        put(d, bx, by + int(52 * 0.34), str(sg["tip"]), 52, (25, 35, 110), center=True)
    pp = pr["photo"]
    x, y, w, h = pp["xywh"]
    k = ease((t - 0.2) / 0.5)
    if k > 0:
        p = photo_frame(pp, t, gt)
        sc = 0.6 + 0.4 * k
        if sc < 0.999:
            p = p.resize((max(1, int(p.width * sc)), max(1, int(p.height * sc))), Image.BILINEAR)
        p = p.rotate((1 - k) * -14 + 1.3 * math.sin(gt * 1.1), resample=Image.BICUBIC, expand=True)
        px, py = x + w / 2 + (1 - k) * W * 0.4, y + h / 2 + 6 * math.sin(gt * 2.0)
        img.paste(p, (int(px - p.width / 2), int(py - p.height / 2)), p)
        if pr.get("path") and k > 0.999:
            draw_path_pill(img, px, py - p.height / 2 + 6, pr["path"], w - 20)
    draw_avatar(img, L, amp, act, gt)
    draw_eq(d, L, amp, act, gt)
    img.paste(bg.crop((0, H - 70, W, H)), (0, H - 70))
    d.rectangle((0, H - 74, int(W * min(1, gt / max(total_t, 1))), H - 70), fill=(255, 214, 70))
    if sg.get("hook") and t < 0.25:
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), 0.55 * (1 - t / 0.25))
    return img

print("✅ ભાગ 3A તૈયાર. હવે ભાગ 3B Run કરો.")