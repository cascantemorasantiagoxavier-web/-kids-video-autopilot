"""YouTube Data API v3 + YouTube Analytics API v2, authenticated with the channel owner's own
OAuth refresh token (GitHub secrets YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN).

Rules this module keeps:
  * a video counts as uploaded only when YouTube returns its id AND videos.list can read it back;
  * a video counts as LIVE only when videos.list reports privacyStatus == "public";
  * before uploading, the channel's recent uploads are searched for the same title, so a job that
    died after the upload but before saving its state can never upload the same video twice.
"""
from __future__ import annotations

import datetime as dt
import os
import random
import time

from .core import check_budget, config, spend

SCOPES_NEEDED = ["https://www.googleapis.com/auth/youtube.upload",
                 "https://www.googleapis.com/auth/youtube.readonly",
                 "https://www.googleapis.com/auth/yt-analytics.readonly",
                 "https://www.googleapis.com/auth/youtube.force-ssl"]


class NotConnected(Exception):
    pass


def connected():
    return all(os.environ.get(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"))


_CLIENTS = {}


def _creds():
    if not connected():
        raise NotConnected("YouTube secrets YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN are not set")
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    c = Credentials(token=None, refresh_token=os.environ["YT_REFRESH_TOKEN"],
                    client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"],
                    token_uri="https://oauth2.googleapis.com/token")
    c.refresh(Request())
    return c


def api(name="youtube"):
    if name not in _CLIENTS:
        from googleapiclient.discovery import build
        version = "v3" if name == "youtube" else "v2"
        _CLIENTS[name] = build(name, version, credentials=_creds(), cache_discovery=False)
    return _CLIENTS[name]


def _execute(req, cost="list"):
    """Execute with retries on transient errors (5xx, 429, network)."""
    from googleapiclient.errors import HttpError
    for attempt in range(6):
        try:
            out = req.execute()
            spend(cost)
            return out
        except HttpError as e:
            if e.resp.status in (429, 500, 502, 503, 504) and attempt < 5:
                time.sleep(2 ** attempt + random.random())
                continue
            raise
        except (ConnectionError, TimeoutError, OSError):
            if attempt < 5:
                time.sleep(2 ** attempt + random.random())
                continue
            raise


def error_reason(e):
    try:
        import json
        j = json.loads(e.content.decode())
        err = j.get("error", {})
        reasons = ",".join(x.get("reason", "") for x in err.get("errors", []))
        return f"{err.get('code')} {reasons}: {err.get('message')}"
    except Exception:
        return str(e)


# ------------------------------------------------------------------ channel

def channel():
    r = _execute(api().channels().list(part="snippet,contentDetails,statistics,status", mine=True))
    items = r.get("items") or []
    if not items:
        raise RuntimeError("this Google account has no YouTube channel")
    c = items[0]
    return {"id": c["id"], "title": c["snippet"]["title"],
            "uploads": c["contentDetails"]["relatedPlaylists"]["uploads"],
            "subscribers": None if c["statistics"].get("hiddenSubscriberCount") else int(c["statistics"].get("subscriberCount", 0)),
            "views": int(c["statistics"].get("viewCount", 0)), "videos": int(c["statistics"].get("videoCount", 0)),
            "made_for_kids_default": c.get("status", {}).get("madeForKids"),
            "long_uploads": c.get("status", {}).get("longUploadsStatus")}


def find_recent_upload(title, uploads_playlist):
    r = _execute(api().playlistItems().list(part="snippet", playlistId=uploads_playlist, maxResults=25))
    for it in r.get("items", []):
        if it["snippet"]["title"].strip() == title.strip():
            return it["snippet"]["resourceId"]["videoId"]
    return None


# ------------------------------------------------------------------ upload

def clean_text(s, limit):
    s = (s or "").replace("<", "‹").replace(">", "›")  # YouTube rejects angle brackets
    return s[:limit]


def upload(path, title, description, tags, publish_at: dt.datetime | None, log=print):
    """Resumable upload. Returns the new video id. publish_at schedules a private->public flip."""
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload
    cfg = config()
    check_budget("youtube_units", 1600 + 50 + 400)
    status = {"privacyStatus": cfg["publishing"]["privacy"], "selfDeclaredMadeForKids": cfg["channel"]["made_for_kids"],
              "containsSyntheticMedia": cfg["publishing"]["contains_synthetic_media"], "embeddable": True,
              "license": "youtube"}
    if publish_at is not None:
        status["privacyStatus"] = "private"
        status["publishAt"] = publish_at.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    # tags: YouTube caps the combined length at ~500 characters
    keep, total = [], 0
    for t in tags:
        t = clean_text(t, 60).replace(",", " ").strip()
        if t and total + len(t) + 2 < 480:
            keep.append(t)
            total += len(t) + 2
    body = {"snippet": {"title": clean_text(title, 100), "description": clean_text(description, 4900),
                        "tags": keep, "categoryId": cfg["channel"]["category_id"],
                        "defaultLanguage": cfg["channel"]["language"],
                        "defaultAudioLanguage": cfg["channel"]["language"]},
            "status": status}
    media = MediaFileUpload(path, chunksize=16 * 1024 * 1024, resumable=True, mimetype="video/mp4")
    req = api().videos().insert(part="snippet,status", body=body, media_body=media, notifySubscribers=True)
    resp, retries = None, 0
    while resp is None:
        try:
            st, resp = req.next_chunk()
            if st:
                log(f"  upload {int(st.progress() * 100)}%")
        except HttpError as e:
            if e.resp.status in (500, 502, 503, 504) and retries < 8:
                retries += 1
                time.sleep(min(60, 2 ** retries) + random.random())
                continue
            raise
        except (ConnectionError, TimeoutError, OSError):
            if retries < 8:
                retries += 1
                time.sleep(min(60, 2 ** retries) + random.random())
                continue
            raise
    spend("videos.insert")
    if "id" not in resp:
        raise RuntimeError(f"YouTube did not return a video id: {resp}")
    return resp["id"]


def set_thumbnail(video_id, jpg):
    from googleapiclient.http import MediaFileUpload
    _execute(api().thumbnails().set(videoId=video_id, media_body=MediaFileUpload(jpg, mimetype="image/jpeg")),
             cost="thumbnails.set")


def upload_captions(video_id, srt_path, language="en"):
    from googleapiclient.http import MediaFileUpload
    body = {"snippet": {"videoId": video_id, "language": language, "name": "English", "isDraft": False}}
    _execute(api().captions().insert(part="snippet", body=body,
                                     media_body=MediaFileUpload(srt_path, mimetype="application/octet-stream")),
             cost="captions.insert")


def video_status(video_id):
    r = _execute(api().videos().list(part="status,snippet,processingDetails,statistics", id=video_id))
    items = r.get("items") or []
    if not items:
        return None
    v = items[0]
    st = v.get("status", {})
    return {"id": video_id, "privacy": st.get("privacyStatus"), "upload": st.get("uploadStatus"),
            "failure": st.get("failureReason"), "rejection": st.get("rejectionReason"),
            "publish_at": st.get("publishAt"), "made_for_kids": st.get("madeForKids"),
            "processing": v.get("processingDetails", {}).get("processingStatus"),
            "title": v.get("snippet", {}).get("title")}


# ------------------------------------------------------------------ statistics

def video_stats(ids):
    out = {}
    for i in range(0, len(ids), 50):
        r = _execute(api().videos().list(part="statistics,contentDetails,status", id=",".join(ids[i:i + 50])))
        for v in r.get("items", []):
            s = v.get("statistics", {})
            out[v["id"]] = {"views": int(s.get("viewCount", 0)), "likes": int(s.get("likeCount", 0)),
                            "comments": int(s.get("commentCount", 0)) if "commentCount" in s else None,
                            "duration": v.get("contentDetails", {}).get("duration"),
                            "privacy": v.get("status", {}).get("privacyStatus")}
    return out


def analytics(ids, start_date):
    """Per-video watch time, retention and subscribers gained. YouTube Analytics lags 1-3 days."""
    if not ids:
        return {}
    end = dt.date.today().isoformat()
    r = _execute(api("youtubeAnalytics").reports().query(
        ids="channel==MINE", startDate=start_date, endDate=end, dimensions="video",
        metrics="views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,likes",
        filters="video==" + ",".join(ids[:200]), maxResults=200, sort="-views"), cost="analytics")
    cols = [c["name"] for c in r.get("columnHeaders", [])]
    out = {}
    for row in r.get("rows", []) or []:
        d = dict(zip(cols, row))
        out[d["video"]] = {k: d[k] for k in cols if k != "video"}
    return out


# ------------------------------------------------------------------ cleaning up the old channel content

def list_uploads(uploads_playlist):
    """Every video on the channel (id, title, published date), newest first."""
    out, token = [], None
    while True:
        r = _execute(api().playlistItems().list(part="snippet,contentDetails", playlistId=uploads_playlist,
                                                maxResults=50, pageToken=token))
        for it in r.get("items", []):
            out.append({"id": it["contentDetails"]["videoId"], "title": it["snippet"]["title"],
                        "published": it["contentDetails"].get("videoPublishedAt") or it["snippet"].get("publishedAt")})
        token = r.get("nextPageToken")
        if not token:
            return out


def delete_video(video_id):
    """Permanent. Needs the youtube.force-ssl permission. Costs 50 quota units."""
    _execute(api().videos().delete(id=video_id), cost="thumbnails.set")  # same 50-unit price
