"""બનેલા વિડિયો YouTube અને Facebook પર અપલોડ કરે.
મોડ: private | public | schedule (schedule = તમે નક્કી કરેલા સમયે આપમેળે public થશે)
ચલાવો:  python publish.py <ફોલ્ડર જેમાં manifest.json છે> <private|public|schedule>
schedule માટે: PUBLISH_TIMES="10:00,19:00" (IST) અને SLOT=1 કે 2"""
import datetime as dt
import json, os, sys
from pathlib import Path
import upload

PLACE = "[यहाँ पूरे वीडियो की लिंक डालें]"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))


def compute_when(spec, slot=1, now=None):
    """'10:00,19:00' માંથી slot નો આગળનો સમય (IST). ઓછામાં ઓછો 25 મિનિટ આગળ."""
    now = now or dt.datetime.now(IST)
    times = [t.strip() for t in (spec or "19:00").split(",") if t.strip()] or ["19:00"]
    hh, mm = map(int, times[min(max(slot, 1), len(times)) - 1].split(":"))
    cand = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
    while cand < now + dt.timedelta(minutes=25):
        cand += dt.timedelta(days=1)
    return cand


def item_when(spec, it, now=None):
    """spec = 'ad1=13:30,ad2=16:00,full=19:30' (IST). દરેક વિડિયોનો પોતાનો સમય.
    સમય નીકળી ગયો હોય (3 કલાક સુધી) તો હમણાંથી 10 મિનિટ પછી, વધુ નીકળી ગયો હોય તો બીજા દિવસે."""
    now = now or dt.datetime.now(IST)
    cfg = {}
    for part in (spec or "").split(","):
        if "=" in part:
            k, v = part.split("=", 1)
            cfg[k.strip().lower()] = v.strip()
    key = "full" if it["kind"] == "full" else f"ad{it.get('n', 1)}"
    dflt = {"ad1": "08:00", "ad2": "13:30", "full": "19:30"}
    hh, mm = map(int, cfg.get(key, dflt.get(key, "19:30")).split(":"))
    cand = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
    soon = now + dt.timedelta(minutes=10)
    if cand < soon:
        if soon - cand <= dt.timedelta(hours=3):
            cand = soon + dt.timedelta(minutes=0 if it["kind"] == "full" else 5 * it.get("n", 1))
        else:
            cand += dt.timedelta(days=1)
    return cand


def publish(items, base, mode, log=print, when_base=None):
    base = Path(base)
    links, fails = {}, 0
    order = sorted(items, key=lambda it: (it["pf"], 0 if it["kind"] == "full" else 1, it.get("n", 0)))
    limit_hit = False
    for it in order:
        pf, path = it["pf"], base / it["file"]
        if it.get("uploaded"):
            log(f"⏭️ {pf} {it['kind']}{it.get('n', '')}: પહેલેથી અપલોડ થયેલું, છોડ્યું")
            if it["kind"] == "full" and it.get("url"):
                links[pf] = it["url"]
            continue
        if limit_hit and pf == "youtube":
            fails += 1
            log(f"⏸️ youtube {it['kind']}{it.get('n', '')}: રોજની મર્યાદા પૂરી, આ બાકી રહ્યું")
            continue
        desc = it["desc"].replace(PLACE, links.get(pf, "(પૂરો વિડિયો અમારી ચેનલ પર જુઓ)"))
        when = None
        if mode == "schedule" and when_base:
            if callable(when_base):
                when = when_base(it)
            else:
                when = when_base + dt.timedelta(minutes=0 if it["kind"] == "full" else 30 * it.get("n", 1))
        privacy = "public" if mode == "schedule" else mode
        tag = f"{pf} {it['kind']}{it.get('n', '')}"
        try:
            if pf == "youtube" and upload.have_youtube():
                thumb = base / it["thumb"] if it.get("thumb") else None
                _, url = upload.youtube_upload(path, it["title"], desc, it.get("tags", []), privacy, thumb, publish_at=when)
            elif pf == "facebook" and upload.have_facebook():
                if it["kind"] == "full":
                    _, url = upload.facebook_video_upload(path, it["title"], desc, privacy == "public", when=when)
                else:
                    _, url = upload.facebook_reel_upload(path, desc, privacy == "public", when=when)
            else:
                log(f"⏭️ {tag}: ચાવીઓ નથી, છોડ્યું")
                continue
            it["uploaded"], it["url"] = True, url
            if it["kind"] == "full":
                links[pf] = url
            log(f"⬆️ {tag} ({mode}{' ' + when.strftime('%d-%m %H:%M IST') if when else ''}): {url}")
        except Exception as e:
            fails += 1
            if "uploadLimitExceeded" in str(e):
                limit_hit = True
                log("⛔ YouTube: આજની અપલોડ મર્યાદા પૂરી થઈ ગઈ છે (રોજ ઓછા વિડિયો જ મૂકી શકાય). 24 કલાક પછી action=publish ચલાવો. વિડિયો Release માં સચવાયેલા છે.")
            else:
                log(f"❌ {tag} અપલોડ ન થયું: {str(e)[:300]}")
    return fails


if __name__ == "__main__":
    d, mode = Path(sys.argv[1]), (sys.argv[2] if len(sys.argv) > 2 else "private")
    man = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
    if not man.get("grounded", True):
        print("⚠️ આ સ્ક્રિપ્ટ Google Search વગર બની હતી. તારીખ/ફીસ ચકાસી લીધી હોય તો જ public/schedule કરવું.", flush=True)
    spec = os.environ.get("PUBLISH_TIMES", "")
    wb = None
    if mode == "schedule":
        wb = (lambda it: item_when(spec, it)) if ("=" in spec or not spec.strip()) else compute_when(spec, int(os.environ.get("SLOT", "1") or 1))
    nf = publish(man["items"], d, mode, print, wb)
    (d / "manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    sys.exit(1 if nf else 0)
