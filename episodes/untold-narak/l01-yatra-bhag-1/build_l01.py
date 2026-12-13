"""L01 long video (16:9) builder.

  python -X utf8 build_l01.py prep      # parts -> trimmed + faster wavs, 16 kHz f32 copies for whisper
  (whisper: wv python wj.py words.json build/p*.f32)
  python -X utf8 build_l01.py json      # voice.wav + episode.json (paragraph times, shots, chapters, cta)
  python -X utf8 build_l01.py render    # music, subs, thumbnail, render at 1920x1080

The channel profile is 9:16 Shorts; this script overrides the video block for the long 16:9 video.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from ytagents import config  # noqa: E402

TEMPO = 1.10          # owner: "raftaar thoda tez" (13 Dec)
GAP_LINE = 0.0        # lines inside a part keep Gemini's own pauses
GAP_PART = 1.1        # pause between chapters
TAIL = 6.0            # silence after the last line so the end card can play
SR = 44100
B = HERE / "build"
A = HERE / "audio"
TITLES = ["शुरुआत", "भोला की ज़िंदगी", "किरदार", "आख़िरी पल", "यमदूत आते हैं", "अंतिम संस्कार",
          "दस दिन, दस पिंड", "तेरहवाँ दिन"]
MOTIONS = ["in", "panr", "out", "panl", "c:0.5,0.4,1.0", "in", "panl", "out", "panr"]


def sh(*cmd):
    subprocess.run(cmd, check=True)


def parts():
    return json.loads((HERE / "voice_parts.json").read_text(encoding="utf-8"))


def prep():
    B.mkdir(exist_ok=True)
    for n in range(len(parts())):
        src = A / f"L01_v{n}.wav"
        trim = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,"
                "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse")
        sh("ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", f"{trim},atempo={TEMPO}",
           "-ac", "1", "-ar", str(SR), str(B / f"p{n}.wav"))
        sh("ffmpeg", "-v", "error", "-y", "-i", str(B / f"p{n}.wav"), "-ac", "1", "-ar", "16000",
           "-f", "f32le", str(B / f"p{n}.f32"))
        print("part", n, "ready")


def dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def words_of(line):
    return [w for w in re.split(r"\s+", line) if re.search(r"[ऀ-ॿ0-9A-Za-z]", w)]


ASP = str.maketrans("भथधघछझठढफखशषणऋ", "बतदगचजटडपकससनर")


def skel(s):
    """Consonant skeleton of Devanagari text (ASR-error tolerant): no matras, aspirates folded."""
    s = s.replace("़", "").translate(ASP)
    return "".join(ch for ch in s if "अ" <= ch <= "ह" or ch.isdigit())


def line_times(lines, ws, total):
    """Map each script line end to a whisper word by aligning consonant skeletons, then snap to the widest pause."""
    import difflib
    if not ws:
        raise SystemExit("no whisper words")
    nW = len(ws)
    wchars, wtag = "", []
    for i, w in enumerate(ws):
        sk = skel(w[0])
        wchars += sk; wtag += [i] * len(sk)
    schars, ends = "", []
    for l in lines:
        schars += skel(l); ends.append(len(schars) - 1)
    sm = difflib.SequenceMatcher(None, schars, wchars, autojunk=False)
    blocks = sm.get_matching_blocks()

    def map_char(c):
        best = None
        for a, b, n in blocks:
            if n and a <= c < a + n:
                return wtag[b + (c - a)]
            if n and a + n - 1 < c:
                best = wtag[b + n - 1]
        return best if best is not None else 0

    cuts = []
    for k in range(len(lines) - 1):
        guess = max(0, min(nW - 2, map_char(ends[k])))
        best, bg = guess, -1
        for j in range(max(0, guess - 1), min(nW - 1, guess + 2)):
            gap = ws[j + 1][1] - ws[j][2]
            g = gap - 0.15 * abs(j - guess)
            if g > bg:
                best, bg = j, g
        if cuts and best <= cuts[-1]:
            best = min(nW - 2, cuts[-1] + 1)
        cuts.append(best)
    out, start = [], 0.0
    for k in range(len(lines)):
        if k < len(cuts):
            end = ws[cuts[k]][2]
            nxt = ws[cuts[k] + 1][1]
            mid = (end + nxt) / 2
            out.append([start, min(mid, end + 0.35)])
            start = max(mid, nxt - 0.25)
        else:
            out.append([start, total])
    return out


def build_json():
    P = parts()
    W = json.loads((B / "words.json").read_text(encoding="utf-8"))
    W = {Path(k).stem: v for k, v in W.items()}
    smap = json.loads((HERE / "shot_map.json").read_text(encoding="utf-8"))["parts"]
    # voice.wav: parts joined with a pause
    pieces, off, offsets = [], 0.0, []
    sil = B / "gap.wav"
    sh("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", str(GAP_PART), str(sil))
    tail = B / "tail.wav"
    sh("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", str(TAIL), str(tail))
    for n in range(len(P)):
        if n:
            pieces.append(sil); off += GAP_PART
        offsets.append(off)
        pieces.append(B / f"p{n}.wav"); off += dur(B / f"p{n}.wav")
    pieces.append(tail)
    lst = B / "concat.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in pieces), encoding="utf-8")
    sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c:a", "pcm_s16le",
       str(A / "voice.wav"))
    total = dur(A / "voice.wav")

    paras, shots, chapters, per_part = [], [], [], []
    for n, part in enumerate(P):
        lt = line_times(part["lines"], W[f"p{n}"], dur(B / f"p{n}.wav"))
        assert len(smap[n]) == len(part["lines"]), f"shot_map part {n}: {len(smap[n])} != {len(part['lines'])}"
        first = len(paras)
        chapters.append({"t": round(offsets[n], 2), "para": first, "title": TITLES[n],
                         "card": n not in (0, 2), "card_text": TITLES[n]})
        for k, (text, (a, b)) in enumerate(zip(part["lines"], lt)):
            paras.append({"text": text, "t0": round(offsets[n] + a, 2), "t1": round(offsets[n] + b, 2)})
        per_part.append((first, len(paras)))
    # shots: each line's images split evenly from its start to the next line's start
    mi = 0
    flat = [keys for part in smap for keys in part]
    for i, keys in enumerate(flat):
        t0 = paras[i]["t0"]
        t1 = paras[i + 1]["t0"] if i + 1 < len(paras) else total
        step = (t1 - t0) / len(keys)
        for j, k in enumerate(keys):
            t = round(t0 + j * step, 2)
            if shots and shots[-1]["img"] == k:
                shots[-1]["motion"] = "out"
                continue
            shots.append({"t": t, "img": k, "motion": MOTIONS[mi % len(MOTIONS)]})
            mi += 1
    # long single-image stretches (> 9 s) get a second, different camera move on the same image
    extra = []
    for i, s in enumerate(shots):
        nxt = shots[i + 1]["t"] if i + 1 < len(shots) else total
        if nxt - s["t"] > 9:
            extra.append({"t": round((s["t"] + nxt) / 2, 2), "img": s["img"],
                          "motion": "panl" if s["motion"] != "panl" else "panr"})
    shots = sorted(shots + extra, key=lambda s: s["t"])
    shots[0]["t"] = 0.0

    def line_t(part, k):
        return paras[per_part[part][0] + k]["t0"]

    overlays = [
        {"t": line_t(5, 10) + 0.3, "dur": 3.5, "style": "Title", "text": "मटके का सच"},
        {"t": line_t(6, 0) + 0.3, "dur": 3.5, "style": "Title", "text": "10 दिन · 10 पिंड"},
        {"t": line_t(7, 11) + 0.3, "dur": 3.5, "style": "Title", "text": "86,000 योजन"},
        {"t": line_t(7, 14) + 2.0, "dur": 3.5, "style": "Title", "text": "वैतरणी"},
    ]
    last = paras[-1]["t0"]
    ep = {
        "channel": "untold-narak", "slug": "l01-yatra-bhag-1",
        "topic": "भोला की यमलोक यात्रा – भाग 1: मौत के बाद के 13 दिन (गरुड़ पुराण)",
        "paragraphs": paras, "mutes": [], "chapters": chapters, "overlays": overlays, "images": {},
        "shots": shots,
        "cta": {"subscribe_t": round(line_t(2, 3), 2), "subscribe_dur": 10,
                "end_t": round(last, 2), "end_dur": round(total - last, 2),
                "end_thumb": "episodes/untold-narak/l01-yatra-bhag-1/release/thumbnail.jpg",
                "end_label": "भाग 2 जल्द आ रहा है"},
        "series": {"summary": "Part 1 of Bhola ki Yamlok Yatra: Bhola's life (shop, Kamla, Chhotu, Amma's first roti for the cow), death rites (ground, til-kush-tulsi, gold, Gangajal, Bhagavata), Yamdoot and thumb-sized soul, 6 first pindas, kapal kriya, raw pot of milk-water (Garuda Purana) vs pot breaking (tradition), 10 days of pindas building the new body, sapindi, umbrella-sandals-lota daan, day 13 journey, Vaitarani cliffhanger."},
        "voice": {"engine": "gemini-app Puck (84 account voice chat)", "parts": len(P), "gap": GAP_PART,
                  "tempo": TEMPO},
        "thumbnail": [
            {"image": "A04_DOOR_SHADOWS", "lines": ["मरने के बाद", "13 दिन क्या होता है?"], "side": "right",
             "badge": "गरुड़ पुराण", "focus": [0.3, 0.5]},
            {"image": "E04_THUMB_SOUL", "lines": ["मौत के बाद", "आत्मा कहाँ जाती है?"], "side": "left",
             "badge": "गरुड़ पुराण", "focus": [0.6, 0.5]},
        ],
        "thumbnail_choice": "A",
    }
    (HERE / "episode.json").write_text(json.dumps(ep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"episode.json: {len(paras)} lines, {len(shots)} shots, {total/60:.1f} min")


def long_profile(channel):
    p = _orig_profile(channel)
    v = dict(p.get("video", {}))
    v.update({"width": 1920, "height": 1080, "fps": 30, "crossfade": 0.5, "style": "kenburns",
              "vignette": True, "crf": 20, "preset": "medium"})
    p["video"] = v
    p["subtitles"] = {"size": 56, "accent": p.get("subtitles", {}).get("accent", "&H0066E0FF")}
    return p


_orig_profile = config.profile


def render_all():
    config.profile = long_profile
    from ytagents import pipeline as P
    e = config.Episode("untold-narak", "l01-yatra-bhag-1")
    for step in (P.music, P.subs, P.thumbnail, P.render):
        print("==", step.__name__, flush=True)
        step(e)


if __name__ == "__main__":
    {"prep": prep, "json": build_json, "render": render_all}[sys.argv[1]]()
