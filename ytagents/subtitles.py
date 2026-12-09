"""Editor tool: builds the .ass subtitle file (sentences, title card, chapter cards, subscribe badge, end card).

Devanagari needs complex text shaping, so the video is rendered with ffmpeg's ass filter
(shaping=complex) and Spacing must stay 0 - other values break the conjunct letters.
"""
import re

DEFAULT_STYLE = {
    "font": "Noto Sans Devanagari",
    "size": 58,
    "accent": "&H0066E0FF",   # gold (ASS colours are &HAABBGGRR)
    "max_line": 42,
}


def ts(t):
    t = max(0.0, t)
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def sentences(text):
    parts = re.split(r"(?<=[।?!])\s+", text.strip())
    return [p for p in parts if p]


def wrap(text, max_line):
    if len(text) <= max_line:
        return text
    words = text.split()
    best, best_diff = text, 10**9
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        if max(len(a), len(b)) <= max_line + 12:
            d = abs(len(a) - len(b))
            if d < best_diff:
                best, best_diff = a + r"\N" + b, d
    if best_diff == 10**9:  # too long for two lines: greedy lines of max_line
        lines, cur = [], ""
        for w in words:
            if cur and len(cur) + 1 + len(w) > max_line:
                lines.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        lines.append(cur)
        best = r"\N".join(lines)
    return best


def header(style):
    f, acc = style["font"], style["accent"]
    sz = style["size"]
    return f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{f},{sz},&H00FFFFFF,&H000000FF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,3,2,2,140,140,60,1
Style: Big,{f},130,{acc},&H000000FF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,5,3,5,80,80,0,1
Style: Chapter,{f},70,{acc},&H000000FF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,4,3,8,80,80,70,1
Style: Title,{f},118,&H00FFFFFF,&H000000FF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,5,4,5,80,80,0,1
Style: Small,{f},56,{acc},&H000000FF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,4,3,5,80,80,0,1
Style: Sub,{f},52,&H00FFFFFF,&H000000FF,&H002020D0,&H002020D0,1,0,0,0,100,100,0,0,3,14,0,9,40,60,60,1
Style: Thumb,{f},150,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,9,0,7,70,70,60,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def event(t0, t1, style, text, layer=0):
    return f"Dialogue: {layer},{ts(t0)},{ts(t1)},{style},,0,0,0,,{text}\n"


def build(ep, style=None):
    """ep = episode.json dict with timed paragraphs. Returns ASS text."""
    st = dict(DEFAULT_STYLE, **(style or {}))
    out = header(st)
    hidden = {o.get("replaces_para") for o in ep.get("overlays", []) if o.get("replaces_para") is not None}
    for i, p in enumerate(ep["paragraphs"]):
        if i in hidden or not p.get("subtitle", True):
            continue
        sents = sentences(p["text"])
        t0, t1 = p["t0"], p["t1"]
        span = t1 - t0
        total = sum(len(s) for s in sents) or 1
        t = t0
        for s in sents:
            d = span * len(s) / total
            out += event(t, t + d - 0.05, "Default", wrap(s, st["max_line"]))
            t += d
    fade = r"{\fad(500,500)}"
    for o in ep.get("overlays", []):
        txt = o["text"]
        if o.get("pos"):
            txt = rf"{{\pos({o['pos'][0]},{o['pos'][1]})}}" + txt
        out += event(o["t"], o["t"] + o.get("dur", 2.5), o.get("style", "Big"),
                     (r"{\fad(150,250)}" if o.get("style", "Big") == "Big" else fade) + txt, layer=2)
    for i, c in enumerate(ep.get("chapters", [])):
        if c.get("card", True) and c["t"] > 1:
            out += event(c["t"], c["t"] + 4, "Chapter", fade + c.get("card_text", f"अध्याय {i} · {c['title']}"), layer=2)
    sub = ep.get("subscribe_badge")
    if sub:
        out += event(sub["t"], sub["t"] + sub.get("dur", 9), "Sub", r"{\fad(300,300)}" + sub.get("text", "सब्सक्राइब करें"), layer=3)
    poll = ep.get("poll_card")
    if poll and poll.get("options") and "t" in poll:
        q = poll.get("question", "अगला एपिसोड आप चुनिए")
        opts = r"\N".join(f"{i+1} · {o}" for i, o in enumerate(poll["options"]))
        out += event(poll["t"], poll["t"] + poll.get("dur", 9), "Chapter", fade + r"{\fs112}" + q, layer=2)
        out += event(poll["t"] + 0.4, poll["t"] + poll.get("dur", 9), "Small",
                     fade + r"{\pos(960,520)\fs104}" + opts + r"\N{\fs80}कमेंट में 1 या 2 लिखिए", layer=2)
    end = ep.get("end_card")
    if end:
        out += event(end["t"], end["t"] + end.get("dur", 7.5), "Title", r"{\fad(400,600)\fs90}" + end["text"], layer=2)
    return out
