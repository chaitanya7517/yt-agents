"""3 teaser Shorts cut from L01: new hook line + L01 narration lines + CTA line ("पूरी कहानी भाग एक में, लिंक नीचे").

python -X utf8 make_teasers.py   (needs audio/SH_hooks.wav = 6 lines: hook1, cta1, hook2, cta2, hook3, cta3)
Creates episodes/untold-narak/<slug>/ with images (9:16 crops), audio/voice.wav, short.json (times_fixed).
Then: python -X utf8 -m ytagents short untold-narak <slug>
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from ytagents import audio  # noqa: E402

SR = 44100
L = json.loads((HERE / "episode.json").read_text(encoding="utf-8"))["paragraphs"]
HOOKS = ["श्मशान में जो मटका फोड़ा जाता है… गरुड़ पुराण में उसका ज़िक्र तक नहीं है।",
         "पर भोला की आत्मा… उस कच्चे मटके के पास क्यों आई? पूरी कहानी… भाग एक में। लिंक… बायो में और कमेंट में है।",
         "मरते इंसान को… खाट से उतारकर ज़मीन पर क्यों लिटाते हैं?",
         "उस रात भोला के दरवाज़े पर… कौन खड़ा था? पूरी कहानी… भाग एक में। लिंक… बायो में और कमेंट में है।",
         "मरने के बाद… आत्मा का नया शरीर, चावल के पिंड से बनता है।",
         "पर दसवें दिन… भोला को अपनी माँ की रोटी क्यों याद आई? पूरी कहानी… भाग एक में। लिंक… बायो में और कमेंट में है।"]

# slug, badge, hook_text, hook image, L01 line range, image per L01 line, cta image ; crop centre x per image
SHORTS = [
    ("s008-matka-sach", "गरुड़ पुराण | मटके का सच", "ये मटका किसके लिए?", "T1_POT_NIGHT", (61, 63),   # 59-60 repeat the hook -> cut (13 Dec drop-off rule)
     ["F12_RAW_POT", "F12_RAW_POT", "F13_POT_SOUL"], "T1_POT_NIGHT"),
    ("s009-zameen-kyon", "गरुड़ पुराण | आख़िरी पल", "ज़मीन पर क्यों?", "D07_ON_GROUND", (29, 33),
     ["D05_AMMA_ORDERS", "D06_GOBAR_FLOOR", "D07_ON_GROUND", "D08_COT_SHADOW", "D09_TIL_KUSH_TULSI"], "A04_DOOR_SHADOWS"),
    ("s010-pind-se-sharir", "गरुड़ पुराण | 10 दिन", "चावल से नया शरीर?", "G03_NEW_BODY", (70, 78),
     ["G03_NEW_BODY", "G04_DAILY_PIND", "G05_FOUR_PARTS", "G06_HEAD", "G07_NECK_HEART", "G08_BACK_NAVEL",
      "G09_HIPS_THIGHS", "G10_FULL_BODY", "G11_HUNGER"], "G16_AMMA_ROTI_AGAIN"),
]
CX = {"T1_POT_NIGHT": .66, "F11_POT_BREAK_TRAD": .62, "F12_RAW_POT": .62, "F13_POT_SOUL": .55, "D07_ON_GROUND": .55,
      "D05_AMMA_ORDERS": .66, "D06_GOBAR_FLOOR": .33, "D08_COT_SHADOW": .45, "D09_TIL_KUSH_TULSI": .5,
      "A04_DOOR_SHADOWS": .22, "G03_NEW_BODY": .6, "G04_DAILY_PIND": .5, "G05_FOUR_PARTS": .45, "G06_HEAD": .62,
      "G07_NECK_HEART": .65, "G08_BACK_NAVEL": .6, "G09_HIPS_THIGHS": .62, "G10_FULL_BODY": .7, "G11_HUNGER": .55,
      "G16_AMMA_ROTI_AGAIN": .42}
Q_CUT = [3.79, 2.60, 3.58]   # seconds into each CTA clip where "पूरी कहानी" starts (quietest point)


def sh(*c):
    subprocess.run(c, check=True)


def crop(key, out):
    import cv2
    im = cv2.imread(str(HERE / "images" / f"{key}.png"))
    h, w = im.shape[:2]
    h2 = int(h * 0.94)                      # drop the bottom strip (Gemini mark)
    cw = int(h2 * 9 / 16)
    x0 = int(min(max(CX[key] * w - cw / 2, 0), w - cw))
    c = cv2.resize(im[:h2, x0:x0 + cw], (1080, 1920), interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(str(out), c)


def hook_segments():
    src = HERE / "audio" / "SH_hooks.wav"
    sil = audio.silences(src, -40, 0.7)     # long pauses between the 6 lines
    total = audio.duration(src)
    cuts, prev = [], 0.0
    for a, b in sil:
        if a - prev > 1.0:
            cuts.append((max(prev - 0.05, 0), a + 0.1)); prev = b
    if total - prev > 1.0:
        cuts.append((max(prev - 0.05, 0), total))
    if len(cuts) != 6:
        raise SystemExit(f"expected 6 hook lines, found {len(cuts)}: {cuts}")
    return src, cuts


def main():
    src, cuts = hook_segments()
    voice = HERE / "audio" / "voice.wav"
    for n, (slug, badge, htxt, himg, (a, b), imgs, cimg) in enumerate(SHORTS):
        d = ROOT / "episodes" / "untold-narak" / slug
        for s in ("images", "audio", "build", "output", "release"):
            (d / s).mkdir(parents=True, exist_ok=True)
        parts, lines, times, t = [], [], [], 0.0
        # hook
        h0, h1 = cuts[2 * n]
        f = d / "build" / "a0.wav"
        sh("ffmpeg", "-v", "error", "-y", "-ss", f"{h0}", "-to", f"{h1}", "-i", str(src), "-ac", "1", "-ar", str(SR), str(f))
        dh = audio.duration(f); parts.append(f)
        lines.append({"img": "K00_HOOK", "text": HOOKS[2 * n]}); times.append([0.0, round(dh, 2)]); t = dh + 0.15
        crop(himg, d / "images" / "K00_HOOK.png")
        # L01 lines (one segment)
        s0, s1 = L[a]["t0"] - 0.05, L[b]["t1"] + 0.1
        f = d / "build" / "a1.wav"
        sh("ffmpeg", "-v", "error", "-y", "-ss", f"{s0}", "-to", f"{s1}", "-i", str(voice), "-ac", "1", "-ar", str(SR), str(f))
        gap = d / "build" / "gap.wav"
        sh("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", "0.15", str(gap))
        parts += [gap, f]
        for i, k in enumerate(range(a, b + 1)):
            key = f"K{i+1:02d}_{imgs[i]}"
            crop(imgs[i], d / "images" / f"{key}.png")
            lines.append({"img": key, "text": L[k]["text"]})
            times.append([round(t + L[k]["t0"] - s0, 2), round(t + L[k]["t1"] - s0, 2)])
        t += s1 - s0
        # CTA
        c0, c1 = cuts[2 * n + 1]
        f = d / "build" / "a2.wav"
        # question part of the old CTA line + new tail "पूरी कहानी… भाग एक में। लिंक… बायो में और कमेंट में है।"
        sh("ffmpeg", "-v", "error", "-y", "-ss", f"{c0}", "-to", f"{c0 + Q_CUT[n]}", "-i", str(src),
           "-ss", "0", "-to", "3.5", "-i", str(HERE / "audio" / "SH_tail.wav"),
           "-filter_complex", f"[0:a]aresample={SR},aformat=channel_layouts=mono,apad=pad_dur=0.2[q];"
           f"[1:a]aresample={SR},aformat=channel_layouts=mono[t];[q][t]concat=n=2:v=0:a=1", str(f))
        parts += [gap, f]; t += 0.15
        dc = audio.duration(f)
        crop(cimg, d / "images" / "K99_CTA.png")
        lines.append({"img": "K99_CTA", "text": HOOKS[2 * n + 1]})
        times.append([round(t, 2), round(t + dc, 2)])
        lst = d / "build" / "concat.txt"
        lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")
        sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c:a", "pcm_s16le",
           str(d / "audio" / "voice.wav"))
        short = {"badge": badge, "hook_text": htxt,
                 "end_text": "पूरी कहानी | भाग 1\\Nलिंक बायो और कमेंट में", "end_from_line": len(lines) - 1,
                 "lines": lines, "times_fixed": times, "source": "teaser of l01-yatra-bhag-1"}
        (d / "short.json").write_text(json.dumps(short, ensure_ascii=False, indent=1), encoding="utf-8")
        print(slug, f"{audio.duration(d / 'audio' / 'voice.wav'):.1f}s", len(lines), "lines")


if __name__ == "__main__":
    main()
