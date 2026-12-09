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

META = {
    "title": "1925 की ठंड: गीज़र नहीं था, तो लोग नहाते कैसे थे? | 100 साल पहले की सर्दी",
    "privacy": "private",
    "description": """1925 की बात सोचिए... पौष की सुबह, घना कोहरा, और सामने पीतल के लोटे में बर्फ़ जैसा पानी। न गीज़र, न बिजली, न साबुन। तो 100 साल पहले लोग सर्दी में नहाते कैसे थे? 🥶

इस वीडियो में देखिए: धूप में रखे पानी के बर्तन, नहाने से पहले तेल मालिश, सर्दी में भी गुनगुना लगने वाला कुएँ का पानी और उसका विज्ञान, चूल्हे का हंडा, साबुन की जगह उबटन, रीठा और शिकाकाई, संगम की ठंडी डुबकी, कश्मीर की कांगड़ी... और आख़िर में वो तांबे का 'देसी गीज़र' जिसका बिल कभी नहीं आया।

💬 आपके घर में सर्दी में नहाने का कौन-सा देसी तरीका था? कमेंट में ज़रूर लिखिए।

स्रोत (कुछ): 1921 जनगणना (MoSPI; PARI library), गाँवों में बिजली 1947 (Business Insider India; अलग-अलग स्रोतों में संख्या अलग है), Mysore Sandal Soap (Wikipedia), पुणे के तांबट कारीगर (Dastkari Haat Samiti / Google Arts & Culture), हंडे (Kodava heritage), Magh Mela और Kangri (Wikipedia)।
किरदार काल्पनिक हैं; तस्वीरें, आवाज़ और संगीत AI की मदद से बनाए गए हैं।""",
    "tags": ["100 saal pehle", "1925 ki thand", "purane zamane ki sardi", "bina geyser", "old india", "100 साल पहले का भारत",
             "पुराने ज़माने की सर्दी", "देसी गीज़र", "copper bamb", "village life hindi", "desi jugaad", "indian history hindi"],
}

OUTRO = 12.0
THUMBS = [
    {"image": "TH_WELL", "lines": ["1925 की ठंड", "गीज़र नहीं था", "तो नहाते कैसे थे?"], "banner": 1,
     "sizes": [205, 160, 128], "zoom": 1.22, "focus": [1.0, 0.3], "arrow": [590, 640, 735, 500]},
    {"image": "TH_BAMB", "lines": ["1925 की ठंड", "गीज़र नहीं था", "तो नहाते कैसे थे?"], "banner": 1,
     "sizes": [205, 160, 128], "zoom": 1.2, "focus": [1.0, 0.65], "arrow": [560, 655, 705, 535]},
    {"image": "C8_BAMB_INSIDE", "lines": ["ये क्या है?", "सौ साल पुराना", "देसी गीज़र"], "banner": 1,
     "sizes": [200, 140, 180], "zoom": 1.1, "focus": [0.3, 0.4]},
]

IMG = {"H01_DAWN_FOG": "H01b", "H02_LOTA_ICE": "H02b", "H03_NO_GEYSER": "H03b", "H04_TODAY": "H04b",  # 2720 px versions
       "H05_QUESTIONS": "H05b", "H06_OPENLOOP": "H06b", "H08_RECAP": "H08b", "C5_UBTAN_APPLY": "C5_UBTAN_APPLYb"}
FOCUS = json.loads((E / "focus.json").read_text(encoding="utf-8")) if (E / "focus.json").exists() else {}  # close-up points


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
        "overlays": [{"para": keys.index(k), "offset": 1.0, "dur": 4.0, "style": "Title",
                      "text": r"{\an8\pos(960,70)\fs132\c&H0000D7FF&\bord7}" + t}
                     for k, t in OVERLAYS.items()],
        "images": {},
        "poll_card": {"para": keys.index("E5_POLL"), "dur": 17, "question": "अगला एपिसोड आप चुनिए",
                      "options": ["घड़ी नहीं थी, समय कैसे जानते थे?", "100 साल पहले ₹1 में क्या आता था?"]},
        "series": {
            "summary": "100 years ago (1920s) winter baths without a geyser: sun first, oil massage, well water "
                       "that feels warm (groundwater), chulha handa, ubtan/reetha/datun, Makar Sankranti dip and "
                       "kalpvas, Kashmir kangri, and the desi geyser - Maharashtra's copper bamb.",
            "next_poll": src["next_poll"]},
        "meta": META, "thumbnail": THUMBS, "thumbnail_choice": "B",
        "voice": {"engine": "gemini-app voice A (Charon)", "parts": 4, "gap": 0.6},
    })
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print("prep ok:", len(d["paragraphs"]), "paragraphs")


def finish():
    p = E / "episode.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    paras = d["paragraphs"]
    d["shots"] = []
    for x, k in zip(paras, keys):
        shot = {"t": x["t0"], "img": IMG.get(k, k), "motion": "in"}
        if shot["img"] in FOCUS:
            shot["focus"] = FOCUS[shot["img"]]
        d["shots"].append(shot)
    total = round(d["duration"] + OUTRO, 2)  # mix.wav = voice + OUTRO seconds of music for the end screen
    d.pop("end_card", None)  # the animated end screen replaces it
    mid = paras[keys.index("MID_ASK")]
    d["cta"] = {"subscribe_t": mid["t0"], "subscribe_dur": 10, "end_t": round(total - OUTRO + 0.3, 2), "end_dur": OUTRO - 0.3,
                "end_thumb": "episodes/old-india/ep05-raat-bina-bijli/release/thumbnail.jpg",
                "end_label": "पिछला एपिसोड देखिए"}
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print("finish ok:", len(d["shots"]), "shots, duration", total)


{"prep": prep, "finish": finish}[sys.argv[1]]()
