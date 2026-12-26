"""YouTube અને Facebook પર ઓટો-અપલોડ. બધી ચાવીઓ environment (GitHub Secrets) માંથી આવે છે."""
import os, time
from pathlib import Path
import requests

GRAPH = "https://graph.facebook.com/v21.0"
GRAPH_VIDEO = "https://graph-video.facebook.com/v21.0"


def have_youtube():
    return all(os.environ.get(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"))


def have_facebook():
    return all(os.environ.get(k) for k in ("FB_PAGE_ID", "FB_PAGE_TOKEN"))


# ---------------- YouTube ----------------
def youtube_upload(path, title, description, tags, privacy="private", thumb=None, publish_at=None):
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    creds = Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"],
                        token_uri="https://oauth2.googleapis.com/token",
                        client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"],
                        scopes=["https://www.googleapis.com/auth/youtube"])
    creds.refresh(Request())
    yt = build("youtube", "v3", credentials=creds, cache_discovery=False)

    clean, total = [], 0
    for t in tags:
        t = t.strip().lstrip("#")
        if t and total + len(t) + 1 < 450:
            clean.append(t)
            total += len(t) + 1
    body = {"snippet": {"title": title[:100], "description": description[:4900], "tags": clean,
                        "categoryId": "25", "defaultLanguage": "hi", "defaultAudioLanguage": "hi"},
            "status": {"privacyStatus": "private" if publish_at else privacy, "selfDeclaredMadeForKids": False}}
    if publish_at:
        import datetime as _dt
        body["status"]["publishAt"] = publish_at.astimezone(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    media = MediaFileUpload(str(path), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    vid = resp["id"]
    if thumb and Path(thumb).exists():
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(thumb))).execute()
        except Exception as e:  # થંબનેલ માટે ચેનલ verified જોઈએ
            print("  ⚠️ થંબનેલ ન મૂકાઈ:", str(e)[:120])
    return vid, f"https://youtu.be/{vid}"


# ---------------- Facebook ----------------
def _fb_check(r):
    if not r.ok:
        raise RuntimeError(f"Facebook ભૂલ {r.status_code}: {r.text[:300]}")
    return r.json()


def facebook_video_upload(path, title, description, publish=True, when=None):
    pid, tok = os.environ["FB_PAGE_ID"], os.environ["FB_PAGE_TOKEN"]
    with open(path, "rb") as f:
        r = requests.post(f"{GRAPH_VIDEO}/{pid}/videos",
                          data=dict({"access_token": tok, "title": title[:200], "description": description[:60000],
                                     "published": "true" if (publish and not when) else "false"},
                                    **({"scheduled_publish_time": int(when.timestamp()),
                                        "unpublished_content_type": "SCHEDULED"} if when else {})),
                          files={"source": f}, timeout=1800)
    vid = _fb_check(r)["id"]
    return vid, f"https://www.facebook.com/watch/?v={vid}"


def facebook_reel_upload(path, description, publish=True, when=None):
    pid, tok = os.environ["FB_PAGE_ID"], os.environ["FB_PAGE_TOKEN"]
    size = os.path.getsize(path)
    st = _fb_check(requests.post(f"{GRAPH}/{pid}/video_reels",
                                 data={"upload_phase": "start", "access_token": tok}, timeout=120))
    vid, up_url = st["video_id"], st["upload_url"]
    with open(path, "rb") as f:
        r = requests.post(up_url, data=f, timeout=1800,
                          headers={"Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(size)})
    _fb_check(r)
    fin = _fb_check(requests.post(f"{GRAPH}/{pid}/video_reels",
                                  data=dict({"upload_phase": "finish", "video_id": vid, "access_token": tok,
                                             "video_state": "SCHEDULED" if when else ("PUBLISHED" if publish else "DRAFT"),
                                             "description": description[:2000]},
                                            **({"scheduled_publish_time": int(when.timestamp())} if when else {})), timeout=300))
    return vid, f"https://www.facebook.com/reel/{vid}"
