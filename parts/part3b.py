# ===== ભાગ 3B (ફાઇનલ): અવાજ + અવાજ-પ્રભાવ + વિડિયો બનાવનાર =====
assert "frame" in globals() and "prepare" in globals(), "પહેલા ભાગ 3A Run કરો."

# ---------- અવાજ (AI) ----------
def style_of(text):
    return STYLE["hook" if text in HOOK_TEXTS else "normal"]

async def _edge_once(text, voice, st, path):
    await asyncio.wait_for(edge_tts.Communicate(text, voice, rate=st["rate"], pitch=st["pitch"]).save(str(path)), 60)

def _gtts_once(text, path):
    from gtts import gTTS
    gTTS(text, lang="hi").save(str(path))

async def tts(text):
    st = style_of(text)
    k = hashlib.md5(f"{VOICE}|{st['rate']}|{st['pitch']}|{text}".encode()).hexdigest()
    p = WORK/f"tts-{k}.npy"
    if p.exists():
        return np.load(p)
    path = WORK/"line.mp3"
    arr, err = None, ""
    voices = [VOICE, "hi-IN-SwaraNeural" if "Madhur" in VOICE else "hi-IN-MadhurNeural"]
    for a in range(7):
        for kind in ("edge", "gtts") if a >= 3 else ("edge",):
            try:
                path.unlink(missing_ok=True)
                if kind == "edge":
                    await _edge_once(text, voices[a % 2 if a >= 4 else 0], st, path)
                else:
                    await asyncio.to_thread(_gtts_once, text, path)
                raw = ffmpeg(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"])
                if len(raw) > 2000:
                    arr = np.frombuffer(raw, np.int16).copy()
                    break
            except Exception as e:
                err = f"{kind}: {type(e).__name__} {str(e)[:120]}"
        if arr is not None:
            break
        print(f"  ⚠️ અવાજ પ્રયાસ {a + 1}/7 નિષ્ફળ ({err}). ફરી...", flush=True)
        await asyncio.sleep(min(20, 2 * (a + 1) ** 2))
    if arr is None:
        raise Stop("અવાજ બનતો નથી. છેલ્લી ભૂલ: " + err)
    await asyncio.sleep(0.4)
    np.save(p, arr)
    return arr

# ---------- અવાજ-પ્રભાવ ----------
def _norm(a):
    return (a / (np.abs(a).max() + 1e-6)).astype(np.float32)

def make_keys():
    rs = np.random.RandomState(3)
    ks = []
    for f in (1800, 2300, 2900, 3400):
        n = int(SR * 0.035)
        t = np.arange(n) / SR
        env = np.exp(-t * 260)
        nz = rs.randn(n)
        nz = nz - np.convolve(nz, np.ones(8) / 8, mode="same")
        ks.append(_norm((nz * 0.8 + np.sin(2 * np.pi * f * t) * 0.5) * env))
    n = int(SR * 0.06)
    t = np.arange(n) / SR
    space = _norm(np.sin(2 * np.pi * 140 * t) * np.exp(-t * 60) + rs.randn(n) * 0.3 * np.exp(-t * 200))
    return ks, space

def make_whoosh(dur=0.4):
    n = int(SR * dur)
    t = np.linspace(0, 1, n)
    lp = np.convolve(np.random.RandomState(9).randn(n), np.ones(40) / 40, mode="same")
    return _norm(lp * (np.sin(np.pi * t) ** 2))

def make_paper(dur=0.16):
    n = int(SR * dur)
    t = np.linspace(0, 1, n)
    nz = np.random.RandomState(4).randn(n)
    return _norm((nz - np.convolve(nz, np.ones(12) / 12, mode="same")) * (np.sin(np.pi * t) ** 2))

def make_ding(dur=0.35):
    n = int(SR * dur)
    t = np.arange(n) / SR
    return _norm(np.sin(2 * np.pi * 1760 * t) * np.exp(-t * 9))

def add_fx(audio, fx, at, gain):
    if gain <= 0 or at < 0 or at >= len(audio):
        return
    seg = fx[:len(audio) - at] * gain * 32767
    audio[at:at + len(seg)] += seg

# ---------- વિડિયો બનાવનાર ----------
async def render(scenes, mode, name, day, thumb=False):
    L = LAYOUTS[mode]
    W, H = L["W"], L["H"]
    SPF = SR // FPS
    day_text = hi_date(day)
    AV.clear()
    prep = [prepare(sg, L) for sg in scenes]
    waves, meta = [], []
    for k, sg in enumerate(scenes, 1):
        w = await tts(sg["spoken"])
        w = np.concatenate([np.zeros(int(SR * 0.12), np.int16), w, np.zeros(int(SR * 0.3), np.int16)])
        n = max(math.ceil(len(w) / SR * FPS), int((1.0 if sg.get("hook") else 1.2) * FPS))
        w = np.pad(w, (0, n * SPF - len(w)))
        rms = np.sqrt((w.reshape(n, SPF).astype(np.float32) ** 2).mean(1))
        p95 = np.percentile(rms, 95) + 1
        raw = np.clip(rms / p95, 0, 1)
        voiced = (np.convolve((rms > 0.12 * p95).astype(float), np.ones(3), mode="same") > 0).astype(float)
        cum = np.cumsum(voiced)
        lead = np.concatenate([cum[2:], np.repeat(cum[-1], 2)])
        frac = np.minimum(1.0, lead / max(cum[-1], 1.0))
        waves.append(w)
        meta.append((n, np.convolve(raw, np.ones(3) / 3, mode="same"), np.convolve(raw, np.ones(9) / 9, mode="same"), frac))
        if k % 5 == 0 or k == len(scenes):
            print(f"  🔊 {k}/{len(scenes)} અવાજ તૈયાર")
    total = sum(m[0] for m in meta)
    audio = np.concatenate(waves).astype(np.float32)
    keys, space = make_keys()
    wh, pa, ding = make_whoosh(), make_paper(), make_ding()
    rs = np.random.RandomState(5)
    counts, off = [], 0
    for sg, pr, (n, amp, act, frac) in zip(scenes, prep, meta):
        card = pr["card"]
        cs = np.rint(frac * card["total"]).astype(int)
        counts.append(cs)
        prev = 0
        for i in range(n):
            c = int(cs[i])
            if c > prev:
                m_ = min(c - prev, 6)
                for j in range(m_):
                    ch = card["flat"][min(prev + j, len(card["flat"]) - 1)] if card["flat"] else "a"
                    fx = space if ch == " " else keys[rs.randint(len(keys))]
                    add_fx(audio, fx, off + i * SPF + int(j * SPF / m_), KEY_VOL)
                if c >= card["total"] and prev < card["total"]:
                    add_fx(audio, ding, off + i * SPF + int(0.05 * SR), DING_VOL)
                prev = c
        add_fx(audio, wh, off + int(0.2 * SR), WHOOSH_VOL)
        ph = pr["photo"]
        if ph["kind"] == "seq":
            for j in range(1, len(ph["frames"])):
                add_fx(audio, pa, off + int((0.3 + 0.9 * j) * SR), PAPER_VOL)
        off += n * SPF
    audio = np.clip(audio, -32768, 32767).astype(np.int16)
    wav = WORK/f"{name}.wav"
    with wavlib.open(str(wav), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes(audio.tobytes())
    out = WORK/f"{name}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                           "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    done, starts = 0, []
    for k, (sg, pr, (n, amp, act, frac), cs) in enumerate(zip(scenes, prep, meta, counts), 1):
        starts.append(done / FPS)
        for i in range(n):
            on = i / FPS > 0.1
            img = frame(sg, pr, L, i, float(amp[i]) if on else 0.0, float(act[i]) if on else 0.0,
                        (done + i) / FPS, total / FPS, day_text, int(cs[i]))
            if thumb and k == 1 and i == min(n - 1, int(0.8 * FPS)):
                img.save(OUT/f"{name}.jpg", quality=92)
            ff.stdin.write(img.tobytes())
        done += n
        if k % 5 == 0 or k == len(scenes):
            print(f"  🎞️ {k}/{len(scenes)} સીન તૈયાર")
    ff.stdin.close()
    ff.wait()
    if ff.returncode:
        raise Stop("વિડિયો બનાવવામાં ભૂલ (ffmpeg).")
    final = OUT/f"{name}.mp4"
    shutil.copy(str(out), str(final))
    return final, total / FPS, starts

print("✅ ભાગ 3B તૈયાર. હવે સેલ A Run કરો.")