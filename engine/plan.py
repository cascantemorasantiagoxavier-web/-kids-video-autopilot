"""The daily production plan: loading, validation and the pre-production quality gate.

The plan is what Claude (the brain) writes each morning in plans/<date>/plan.json. Nothing gets
voiced or rendered until it passes this gate, which runs the YouTube Skills' own tools:

  * yt-script/hookscore.py   scores the five hooks; the chosen hook must clear the bar
  * yt-package/title.py      lints the title + thumbnail pairing
  * yt-chapters rules        (applied after render, see render.chapters)

plus the checks that matter for a kids channel and for a daily channel: no repeated topic, no
recycled script, no third-party characters or brands, safe SVG artwork only.
"""
from __future__ import annotations

import json
import math
import os
import re
import subprocess
import sys

from .core import HISTORY_PATH, PLANS, SKILLS, config, load_json

FORMATS = {"fun_facts", "quiz", "would_you_rather", "riddles", "story", "how_it_works", "countdown",
           "what_if", "spot_the_difference", "guess_the_animal", "song_story"}
MOTIONS = {"zoom_in", "zoom_out", "pan_left", "pan_right", "pan_up", "pan_down", "still"}
SCENE_TYPES = {"illustration", "card", "quiz"}

# Characters, shows, games and brands a kids channel must not use without a licence. Not
# exhaustive - the brain is told the rule - but this catches the usual viral-for-kids traps.
PROTECTED = ["disney", "pixar", "marvel", "elsa", "olaf", "mickey", "minnie", "bluey",
             "cocomelon", "peppa", "paw patrol", "pokemon", "pokémon", "pikachu", "mario", "luigi",
             "sonic", "minecraft", "roblox", "fortnite", "skibidi", "sprunki", "huggy", "poppy playtime",
             "spongebob", "spider-man", "spiderman", "batman", "superman", "barbie", "lego", "hot wheels",
             "baby shark", "pinkfong", "ms rachel", "blippi", "hello kitty", "sesame street", "elmo",
             "toy story", "minions", "shrek", "moana", "encanto", "harry potter", "star wars",
             "among us", "garten of banban", "labubu"]
BLOOD_GORE = ["bleed", "wound", "injur", "gore", "gory", "bite", "bitten", "stab", "attack", "hurt", "pain\\b",
              "scar\\b", "dead\\b", "death", "die\\b", "dying", "fight", "vampire", "monster"]
UNSAFE = ["kill", "killed", "blood", "gun", "guns", "dead body", "murder", "suicide", "drugs", "alcohol",
          "beer", "sexy", "porn", "hate", "stupid", "idiot", "shut up", "creepy", "nightmare", "horror",
          "weapon", "knife", "bomb", "war crime", "smoking", "vape"]


class PlanError(Exception):
    pass


def plan_dir(date_iso):
    return os.path.join(PLANS, date_iso)


def load(date_iso):
    p = os.path.join(plan_dir(date_iso), "plan.json")
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError as e:
            raise PlanError(f"plan.json is not valid JSON: {e}")


def _skill_tool(rel, *args):
    out = subprocess.run([sys.executable, "-I", os.path.join(SKILLS, rel), *args, "--json"],
                         capture_output=True, text=True, timeout=60)
    if out.returncode != 0:
        raise PlanError(f"{rel} failed: {out.stderr.strip()[:300]}")
    return json.loads(out.stdout)


def score_hooks(hooks):
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write("\n".join(h.replace("\n", " ") for h in hooks))
        path = f.name
    try:
        return _skill_tool("yt-script/hookscore.py", path)
    finally:
        os.unlink(path)


def lint_title(title, thumb):
    return _skill_tool("yt-package/title.py", "--title", title, "--thumb", thumb)[0]


def words(t):
    return re.findall(r"[a-z0-9']+", t.lower())


def jaccard(a, b):
    a, b = set(a), set(b)
    return len(a & b) / len(a | b) if a | b else 0.0


def shingles(text, k=4):
    """4-word shingles, sampled by a stable hash so history stays small but comparable."""
    import zlib
    w = words(text)
    grams = (" ".join(w[i:i + k]) for i in range(max(0, len(w) - k + 1)))
    return {g for g in grams if zlib.crc32(g.encode()) % 3 == 0}


def full_script(plan):
    parts = []
    for s in plan.get("scenes", []):
        parts += [s.get("narration", ""), s.get("reveal", "")]
    parts.append((plan.get("outro") or {}).get("narration", ""))
    return " ".join(p for p in parts if p)


def _contains(text, term):
    return re.search(r"(?<![a-z])" + re.escape(term) + r"(?![a-z])", text.lower()) is not None


def check_svg(path):
    if not os.path.exists(path):
        return f"missing file {os.path.relpath(path, PLANS)}"
    src = open(path, encoding="utf-8", errors="replace").read()
    if len(src) > 400_000:
        return f"{os.path.basename(path)} is over 400 KB"
    low = src.lower()
    for bad in ("<script", "<foreignobject", "javascript:", "<image", "@import", "url(http", "<iframe"):
        if bad in low:
            return f"{os.path.basename(path)} contains {bad!r} - artwork must be self-contained vector shapes"
    if re.search(r'href\s*=\s*["\'](?!#)', low):
        return f"{os.path.basename(path)} links to an external resource"
    if "<svg" not in low:
        return f"{os.path.basename(path)} is not an SVG"
    try:
        import xml.etree.ElementTree as ET
        ET.fromstring(src)
    except ET.ParseError as e:
        return f"{os.path.basename(path)} is not valid XML ({e}) - escape & as &amp; in text"
    m = re.search(r'viewbox\s*=\s*["\']\s*([\d.\-]+)[ ,]+([\d.\-]+)[ ,]+([\d.]+)[ ,]+([\d.]+)', low)
    if not m:
        return f"{os.path.basename(path)} needs viewBox=\"0 0 1920 1080\""
    w, h = float(m.group(3)), float(m.group(4))
    if abs(w / h - 16 / 9) > 0.02:
        return f"{os.path.basename(path)} viewBox is {w:g}x{h:g}; it must be 16:9 (1920x1080)"
    return None


AMBIENT = {"bubbles", "rays", "motes", "snow", "sparkles"}
LAYER_KEYS = {"svg", "blink", "bob", "period", "sway", "anchor", "pulse", "pulse_period", "grow", "move", "fade",
              "twinkle", "twinkle_period", "breathe", "pop", "on_word", "delay", "depth", "phase"}


def check_layers(d, s):
    """Animated layers (engine/anim.py): safe SVGs, known keys, gentle motion only."""
    errs = []
    layers = s.get("layers") or []
    if not isinstance(layers, list) or len(layers) > 10:
        return ["layers must be a list of at most 10"]
    for k, L in enumerate(layers):
        if not isinstance(L, dict) or not L.get("svg"):
            errs.append(f"layer {k + 1} needs an svg")
            continue
        extra = set(L) - LAYER_KEYS
        if extra:
            errs.append(f"layer {k + 1}: unknown keys {sorted(extra)}")
        for key in ("svg", "blink"):
            if L.get(key):
                err = check_svg(os.path.join(d, "scenes", L[key]))
                if err:
                    errs.append(f"layer {k + 1}: {err}")
        if abs(float(L.get("bob", 0))) > 60 or abs(float(L.get("sway", 0))) > 12:
            errs.append(f"layer {k + 1}: bob <= 60 px and sway <= 12 degrees keep motion calm for kids")
        if abs(float(L.get("breathe", 0))) > 0.4:
            errs.append(f"layer {k + 1}: breathe <= 0.4")
        if float(L.get("period", 3.2)) < 0.8:
            errs.append(f"layer {k + 1}: period under 0.8 s flickers - too fast for young viewers")
    amb = s.get("ambient") or []
    amb = [amb] if isinstance(amb, str) else amb
    for a in amb:
        if a not in AMBIENT:
            errs.append(f"ambient '{a}' unknown; use {sorted(AMBIENT)}")
    return errs


def validate(date_iso, plan=None, history=None):
    """Return a QA report dict. report['ok'] is False when anything blocks production."""
    cfg, q = config(), config()["quality"]
    errors, warnings = [], []
    try:
        plan = plan if plan is not None else load(date_iso)
    except PlanError as e:
        return {"ok": False, "errors": [str(e)], "warnings": []}
    if plan is None:
        return {"ok": False, "errors": ["no plan.json"], "warnings": []}
    d = plan_dir(date_iso)
    history = history if history is not None else load_json(HISTORY_PATH, [])

    def need(key, kind=str):
        v = plan.get(key)
        if not v or not isinstance(v, kind):
            errors.append(f"missing or invalid '{key}'")
        return v

    need("topic"); need("topic_key"); need("title"); need("thumbnail_text"); need("description")
    if plan.get("date") != date_iso:
        errors.append(f"plan date {plan.get('date')!r} does not match folder {date_iso}")
    if plan.get("format") not in FORMATS:
        errors.append(f"format must be one of {sorted(FORMATS)}")
    research = plan.get("research") or {}
    srcs = [s for s in research.get("sources", []) if str(s.get("url", "")).startswith("http")]
    if len(srcs) < 2:
        errors.append("research.sources needs at least 2 real source links (facts for kids must be checked)")

    # --- hooks: yt-script says write FIVE and never hand over one
    hooks = plan.get("hooks") or []
    report = {"hooks": [], "title": None}
    if len(hooks) < 5:
        errors.append("write 5 hook options (yt-script); got %d" % len(hooks))
    hook = plan.get("hook", "")
    if hook and hooks:
        scored = score_hooks(hooks + ([hook] if hook not in hooks else []))
        report["hooks"] = scored
        mine = next((h for h in scored if h["hook"] == hook.strip()), None)
        if mine and mine["verdict"] < q["min_hook_score"]:
            errors.append(f"chosen hook scores {mine['verdict']} ({mine['band']}), under {q['min_hook_score']}: "
                          f"weakest property {min(mine['properties'], key=mine['properties'].get)}")
        best = scored[0]
        if mine and best["verdict"] - mine["verdict"] > 15:
            warnings.append(f"hook option scoring {best['verdict']} beat the chosen one ({mine['verdict']})")
    else:
        errors.append("missing 'hook' (the chosen opening line)")
    scenes = plan.get("scenes") or []
    if scenes and hook:
        first = re.sub(r"\s+", " ", scenes[0].get("narration", "")).strip()
        if not first.lower().startswith(hook.strip().lower()[:40]):
            errors.append("scene 1 narration must open with the chosen hook (the first 15 seconds is the whole job)")

    # --- title + thumbnail as ONE unit (yt-package)
    title, thumb = plan.get("title", ""), plan.get("thumbnail_text", "")
    if title and thumb:
        t = lint_title(title, thumb)
        report["title"] = t
        if t["score"] < q["min_title_score"]:
            errors.append(f"title scores {t['score']}/100: " + "; ".join(m for _, m in t["issues"]))
        if any(k in ("duplicate", "thumb-length", "shouting") for k, _ in t["issues"]):
            errors.append("title/thumbnail pairing: " + "; ".join(m for k, m in t["issues"]
                                                                  if k in ("duplicate", "thumb-length", "shouting")))
    if len(plan.get("titles") or []) < 5:
        warnings.append("yt-package asks for ten title options; fewer were written")

    # --- scenes
    if len(scenes) < q["min_scenes"]:
        errors.append(f"needs at least {q['min_scenes']} scenes, got {len(scenes)}")
    ids = set()
    for i, s in enumerate(scenes):
        tag = f"scene {i + 1} ({s.get('id', '?')})"
        if s.get("id") in ids:
            errors.append(f"{tag}: duplicate id")
        ids.add(s.get("id"))
        typ = s.get("type")
        if typ not in SCENE_TYPES:
            errors.append(f"{tag}: type must be one of {sorted(SCENE_TYPES)}")
            continue
        if not (s.get("narration") or "").strip():
            errors.append(f"{tag}: narration is empty")
        if len(words(s.get("narration", ""))) > 130:
            errors.append(f"{tag}: narration over 130 words - split it into two scenes so the picture changes")
        if typ == "illustration":
            if not s.get("svg"):
                errors.append(f"{tag}: illustration needs an svg")
            if s.get("motion", "zoom_in") not in MOTIONS:
                errors.append(f"{tag}: motion must be one of {sorted(MOTIONS)}")
        if typ == "illustration":
            for err in check_layers(d, s):
                errors.append(f"{tag}: {err}")
        if typ == "card" and not s.get("heading"):
            errors.append(f"{tag}: card needs a heading")
        if typ == "quiz":
            opts = s.get("options") or []
            if not (2 <= len(opts) <= 4) or not s.get("question"):
                errors.append(f"{tag}: quiz needs a question and 2-4 options")
            ans = s.get("answer")
            if ans is not None and not (isinstance(ans, int) and 0 <= ans < len(opts)):
                errors.append(f"{tag}: answer must be the index of the right option, or null for would-you-rather")
            if not (3 <= int(s.get("countdown", 5)) <= 10):
                errors.append(f"{tag}: countdown must be 3-10 seconds")
        for key in ("svg", "icon_svg"):
            if s.get(key):
                err = check_svg(os.path.join(d, "scenes", s[key])) if key == "svg" else None
                if key == "icon_svg" and not os.path.exists(os.path.join(d, "scenes", s[key])):
                    err = f"missing file {s[key]}"
                if err:
                    errors.append(f"{tag}: {err}")
    th = plan.get("thumbnail") or {}
    if th.get("svg"):
        err = check_svg(os.path.join(d, "scenes", th["svg"]))
        if err:
            errors.append(f"thumbnail: {err}")
    elif th.get("scene") not in ids:
        errors.append("thumbnail needs {'scene': <an illustration scene id>} or {'svg': 'thumb.svg'}")

    arts = [s.get("svg") for s in scenes if s.get("svg")]
    distinct = len(set(arts))
    if distinct < q.get("min_distinct_art", 0):
        errors.append(f"only {distinct} different illustrations; draw at least {q['min_distinct_art']} so the picture keeps changing")
    for a in sorted(set(arts)):
        if arts.count(a) > q.get("max_art_reuse", 99):
            errors.append(f"{a} is used {arts.count(a)} times; at most {q['max_art_reuse']} - draw a new picture")

    script = full_script(plan)
    n_words = len(words(script))
    est = n_words / 150 * 60  # yt-script's runtime estimate, 150 wpm
    song = plan.get("song")
    if song:
        # song mode: sung stanzas last exactly their bars; spoken parts as usual; every scene ends on a bar line
        bpm = float(song.get("bpm", 0) or 0)
        if not 70 <= bpm <= 140:
            errors.append("song.bpm must be 70-140 (a toddler-friendly tempo)")
            bpm = 100
        bar = 240 / bpm
        tunes = song.get("tunes") or {}
        if not tunes:
            errors.append("song.tunes needs at least one tune (chords + melody phrases)")
        est = 2.6
        for i, s_ in enumerate(scenes):
            sg = s_.get("sung")
            if sg:
                if sg.get("tune") not in tunes:
                    errors.append(f"scene {i + 1}: sung tune {sg.get('tune')!r} is not in song.tunes")
                for ln in sg.get("lines") or []:
                    if len(words(ln)) > 12:
                        errors.append(f"scene {i + 1}: sung line over 12 words won't fit its bars: {ln[:40]!r}")
                n = len(sg.get("lines") or [])
                if not n:
                    errors.append(f"scene {i + 1}: sung needs lines")
                est += math.ceil(1.0 + n * int(sg.get("bars", 2)) + 0.5) * bar
            else:
                spoken = " ".join(d.get("text", "") for d in s_.get("dialogue") or []) or s_.get("narration", "")
                est += math.ceil((len(words(spoken)) / 150 * 60 + 1.0) / bar) * bar
        est += len(words((plan.get("outro") or {}).get("narration", ""))) / 150 * 60 + 1.5
    if est < cfg["video"]["min_seconds"] * 0.7:
        errors.append(f"script is ~{est:.0f}s of narration; the channel minimum is {cfg['video']['min_seconds']}s")
    if est > cfg["video"]["max_seconds"]:
        errors.append(f"script is ~{est:.0f}s, over the {cfg['video']['max_seconds']}s maximum")

    # --- kid safety and rights
    blob = " ".join([title, thumb, plan.get("description", ""), " ".join(plan.get("tags") or []), script,
                     json.dumps(plan.get("short") or {})])
    for term in PROTECTED:
        if _contains(blob, term):
            errors.append(f"mentions '{term}' - third-party characters, shows, games and brands are off limits")
    for term in UNSAFE:
        if term == "blood" and _contains(blob, term):
            # Biology facts (blue octopus blood, red blood, hearts pumping blood) are fine for kids;
            # blood next to gore or violence is not.
            gore = [g for g in BLOOD_GORE if re.search(r"\b" + g, blob, re.I)]
            if gore:
                errors.append(f"contains 'blood' next to '{gore[0]}' - not suitable for a made-for-kids channel")
            continue
        if _contains(blob, term):
            errors.append(f"contains '{term}' - not suitable for a made-for-kids channel")
    if re.search(r"\b(subscribe|comment below|like this video|smash that)\b", blob, re.I):
        warnings.append("made-for-kids videos should not ask kids to subscribe, like or comment")

    # --- one new video every day: no repeated topic, no recycled script
    past = [h for h in history if h.get("date") != date_iso]
    for h in past:
        if h.get("topic_key") == plan.get("topic_key"):
            errors.append(f"topic_key '{plan.get('topic_key')}' was already used on {h.get('date')}")
        sim = jaccard(words(h.get("title", "")), words(title))
        if sim > q["max_title_similarity"]:
            errors.append(f"title is {sim:.0%} the same as {h.get('date')}'s \"{h.get('title')}\"")
        if h.get("shingles"):
            a, b = set(h["shingles"]), shingles(script)
            if a and b:
                ov = len(a & b) / min(len(a), len(b))
                if ov > q["max_script_similarity"]:
                    errors.append(f"script overlaps {ov:.0%} with {h.get('date')}'s script")

    # --- the Short (optional, vertical, under a minute)
    short = plan.get("short")
    if short and config()["shorts"]["enabled"]:
        ss = short.get("scenes") or []
        if not short.get("title") or not ss:
            errors.append("short needs a title and scenes")
        for i, s in enumerate(ss):
            if not s.get("narration"):
                errors.append(f"short scene {i + 1}: narration is empty")
            if s.get("svg"):
                err = check_svg(os.path.join(d, "scenes", s["svg"]))
                if err:
                    errors.append(f"short scene {i + 1}: {err}")
            elif not any(m.get("id") == s.get("from") and m.get("svg") for m in scenes):
                errors.append(f"short scene {i + 1}: needs 'svg' or 'from' (the id of a main scene that has an svg)")
        sw = len(words(" ".join(s.get("narration", "") for s in ss)))
        if sw / 150 * 60 > config()["shorts"]["max_seconds"] - 6:
            errors.append(f"short narration is {sw} words; keep it under ~125 so it fits in a minute")
        if short.get("hook_text") and len(words(short["hook_text"])) > 7:
            errors.append("short hook_text is the on-screen line for the first 2 seconds - 7 words maximum")

    return {"ok": not errors, "errors": errors, "warnings": warnings, "words": n_words,
            "estimated_seconds": round(est), **report}


def history_entry(date_iso, plan, video_id=None, url=None):
    return {"date": date_iso, "topic": plan.get("topic"), "topic_key": plan.get("topic_key"),
            "format": plan.get("format"), "title": plan.get("title"), "video_id": video_id, "url": url,
            "shingles": sorted(shingles(full_script(plan)))}
