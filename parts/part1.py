# ===== ભાગ 1/7: સેટઅપ અને સાધનો (ઓટો-આવૃત્તિ: Colab વગર પણ ચાલે) =====
import subprocess, re, json, time, math, glob, hashlib, asyncio, shutil, io, base64, os
import datetime as dtm
import wave as wavlib
from pathlib import Path
from getpass import getpass

IN_COLAB = Path("/content").exists()
if IN_COLAB:
    subprocess.run("pip install -q -U edge-tts requests && "
                   "apt-get -qq install -y fonts-noto-core libraqm0 libfribidi0",
                   shell=True, capture_output=True)

import numpy as np
import requests
import edge_tts
from PIL import Image, ImageDraw, ImageFont, ImageFilter, features

# ========= અહીં બદલી શકો =========
CHANNEL = "News Cartoon"
CHANNEL_SPEAK = "न्यूज़ कार्टून"
VOICE = "hi-IN-SwaraNeural"        # પુરુષ અવાજ: "hi-IN-MadhurNeural"
FPS, SR = 15, 24000
MODELS = ["gemini-3.5-flash", "gemini-3.6-flash", "gemini-flash-latest", "gemini-3.5-flash-lite"]
# =================================

IST = dtm.timezone(dtm.timedelta(hours=5, minutes=30))
MONTHS = ("जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर")

# ઓટો-મોડ: SARKARI_ROOT સેટ હોય તો Drive વગર સીધું તે ફોલ્ડર વાપરે (GitHub Actions / કમ્પ્યુટર)
if os.environ.get("SARKARI_ROOT"):
    ROOT, files = Path(os.environ["SARKARI_ROOT"]), None
else:
    try:
        from google.colab import drive, files
        drive.mount("/content/drive")
        ROOT = Path("/content/drive/MyDrive")
    except ImportError:
        ROOT, files = Path("/tmp/drive"), None
BASE = ROOT/"sarkari-channel"
OUT, LIB, CHAR, WORK = BASE/"output", BASE/"library", BASE/"character", Path("/tmp/sarkari-work")
KEY_FILE = BASE/"gemini_key.txt"
for d_ in (OUT, LIB, CHAR, WORK):
    d_.mkdir(parents=True, exist_ok=True)

class Stop(Exception):
    pass

def today():
    return dtm.datetime.now(IST).date()

def hi_date(d):
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"

def ffmpeg(cmd):
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode:
        raise Stop("ffmpeg ભૂલ: " + r.stderr.decode(errors="ignore")[-300:])
    return r.stdout

def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)

def find_font(*pats):
    for p in pats:
        g = glob.glob("/usr/share/fonts/**/" + p, recursive=True)
        if g:
            return g[0]
    return None

DEV = find_font("NotoSansDevanagari-Bold.ttf", "NotoSansDevanagari*.ttf") or find_font("DejaVuSans-Bold.ttf")
LAT = find_font("NotoSans-Bold.ttf", "NotoSans-*.ttf", "DejaVuSans-Bold.ttf") or DEV
if not DEV:
    raise SystemExit("Font મળ્યો નહીં.")
_F = {}

def font(path, size):
    if (path, size) not in _F:
        _F[(path, size)] = ImageFont.truetype(path, size)
    return _F[(path, size)]

def runs(text, size):
    out = []
    for part in re.split(r"([A-Za-z0-9@:/._\-]+)", text):
        if part:
            path = LAT if re.match(r"[A-Za-z0-9@:/._\-]", part) else DEV
            out.append((part, font(path, size)))
    return out

def tw(text, size):
    return sum(f.getlength(p) for p, f in runs(text, size))

def wrap(text, size, maxw):
    lines, cur = [], ""
    for word in str(text).split():
        trial = (cur + " " + word).strip()
        if cur and tw(trial, size) > maxw:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + ([cur] if cur else [])

def put(d, x, y, text, size, fill, stroke=0, center=False, sfill=(25, 20, 45)):
    if center:
        x = x - tw(text, size) / 2
    for part, f in runs(text, size):
        d.text((x, y), part, font=f, fill=fill, anchor="ls", stroke_width=stroke, stroke_fill=sfill)
        x += f.getlength(part)

print("✅ ભાગ 1 તૈયાર. raqm:", features.check("raqm"))
