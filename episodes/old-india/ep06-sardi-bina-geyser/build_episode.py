"""Ep6 builder: script_src.json -> episode.json.
  python episodes/old-india/ep06-sardi-bina-geyser/build_episode.py prep    # before `align`
  python episodes/old-india/ep06-sardi-bina-geyser/build_episode.py finish  # after `align`: shots + cta
"""
import json
import sys
from pathlib import Path

E = Path(__file__).parent
src = json.loads((E / "script_src.json").read_text(encoding="utf-8"))
keys = [p[0] for p in src["paras"]]

OVERLAYS = {  # paragraph key -> big on-screen word/number (Title style)
    "H01_DAWN_FOG": "1925 की ठंड",
    "C1_VILLAGE_WIDE": "1921: 25 करोड़ लोग",
    "C1_VILLAGE_LIFE": "लगभग 89% गाँवों में",
    "C1_NO_ELEC": "1947: ~1500 गाँवों में बिजली",
    "C1_SOAP_CITY": "1916: मैसूर साबुन कारखाना",
    "C2_OIL_GRANDPA": "सरसों · तिल का तेल",
    "C3_SCIENCE": "ज़मीन का पानी: सालभर लगभग एक-सा",
    "C5_UBTAN_MIX": "बेसन + हल्दी + मलाई",
    "C5_REETHA_SOAK": "रीठा · शिकाकाई",
    "C6_DIP": "मकर संक्रांति · प्रयाग",
    "C7_KANGRI": "कांगड़ी",
    "C8_BAMB_REVEAL": "बंब = देसी गीज़र",
}


def prep():
    p = E / "episode.json"
    d = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    d.update({
        "channel": "old-india", "slug": E.name,
        "topic": "100 साल पहले सर्दी में लोग बिना गीज़र के कैसे नहाते थे? (1920s, पूरा भारत)",
        "title_ideas": src["title_ideas"],
        "paragraphs": [{"text": t} for _, t, _ in src["paras"]],
        "mutes": [],
        "chapters": [{"para": i, "title": t, "card": False} for i, t in src["chapters"]],
        "overlays": [{"para": keys.index(k), "offset": 1.0, "dur": 4.0, "style": "Title", "text": t}
                     for k, t in OVERLAYS.items()],
        "images": {},
        "poll_card": {"para": keys.index("E5_POLL"), "dur": 9, "question": "अगला एपिसोड आप चुनिए",
                      "options": ["घड़ी नहीं थी, समय कैसे जानते थे?", "100 साल पहले ₹1 में क्या आता था?"]},
        "series": {
            "summary": "100 years ago (1920s) winter baths without a geyser: sun first, oil massage, well water "
                       "that feels warm (groundwater), chulha handa, ubtan/reetha/datun, Makar Sankranti dip and "
                       "kalpvas, Kashmir kangri, and the desi geyser - Maharashtra's copper bamb.",
            "next_poll": src["next_poll"]},
        "voice": {"engine": "gemini-app voice A (Charon)", "parts": 4, "gap": 0.6},
    })
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print("prep ok:", len(d["paragraphs"]), "paragraphs")


def finish():
    p = E / "episode.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    paras = d["paragraphs"]
    d["shots"] = [{"t": x["t0"], "img": k, "motion": "in"} for x, k in zip(paras, keys)]
    total = d["duration"]
    mid = paras[keys.index("MID_ASK")]
    d["cta"] = {"subscribe_t": mid["t0"], "subscribe_dur": 10, "end_t": round(total - 11, 2), "end_dur": 11.0,
                "end_thumb": "episodes/old-india/ep05-raat-bina-bijli/release/thumbnail.jpg",
                "end_label": "पिछला एपिसोड देखिए"}
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print("finish ok:", len(d["shots"]), "shots, duration", total)


{"prep": prep, "finish": finish}[sys.argv[1]]()
