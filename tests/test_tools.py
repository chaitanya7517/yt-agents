import json
import subprocess
import wave

import numpy as np
import pytest

from ytagents import audio, subtitles, voice
from ytagents.render import shot_times


def test_ts_and_wrap():
    assert subtitles.ts(75.5) == "0:01:15.50"
    w = subtitles.wrap("जगह है महाराष्ट्र के दक्कन पठार पर बसा एक छोटा-सा गाँव... सोनगाँव।", 42)
    assert r"\N" in w and all(len(x) <= 54 for x in w.split(r"\N"))


def test_sentences():
    assert subtitles.sentences("न अलार्म था। फिर भी? हाँ!") == ["न अलार्म था।", "फिर भी?", "हाँ!"]


def test_voice_split_never_over_limit():
    text = "\n".join(["यह एक वाक्य है। " * 40] * 5)
    pieces = voice.split_text(text, 500)
    assert all(len(p) <= 500 for p in pieces)
    assert "".join(pieces).replace("\n", "").replace(" ", "") == text.replace("\n", "").replace(" ", "")


def test_shot_times_by_para():
    ep = {"paragraphs": [{"t0": 0.5, "t1": 3}, {"t0": 3.4, "t1": 9}],
          "shots": [{"para": 0, "img": "A", "motion": "in"}, {"para": 1, "offset": 1.0, "img": "B", "motion": "out"}]}
    assert shot_times(ep) == [0.0, 4.4]


def _tone_file(path, layout, sr=16000):
    sig = []
    for kind, secs in layout:
        n = int(secs * sr)
        sig.append(0.5 * np.sin(2 * np.pi * 220 * np.arange(n) / sr) if kind == "s" else np.zeros(n))
    pcm = (np.concatenate(sig) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())


def test_align_finds_paragraph_pauses(tmp_path):
    f = tmp_path / "v.wav"
    # 3 paragraphs: 4s, 2s, 4s speech with long pauses; short pauses inside paragraphs
    _tone_file(f, [("q", .2), ("s", 2), ("q", .3), ("s", 2), ("q", .8), ("s", 2), ("q", .8), ("s", 2), ("q", .3), ("s", 2), ("q", .2)])
    t = audio.align_paragraphs(["क" * 40, "क" * 20, "क" * 40], f)
    assert abs(t[0][1] - 4.5) < 0.3 and abs(t[1][0] - 5.3) < 0.3 and abs(t[2][0] - 8.1) < 0.3


def test_subtitles_build_hides_replaced_para():
    ep = {"paragraphs": [{"text": "पहला।", "t0": 0, "t1": 1}, {"text": "कैसे?", "t0": 1, "t1": 2}],
          "overlays": [{"t": 1, "dur": 2, "style": "Big", "text": "कैसे?", "replaces_para": 1}],
          "chapters": [{"t": 5, "title": "सुबह", "card_text": "अध्याय 1 · सुबह"}]}
    ass = subtitles.build(ep)
    assert ass.count(",Default,") == 1 and ",Big," in ass and "अध्याय 1 · सुबह" in ass
    assert "Spacing" in ass and ",100,100,0,0," in ass  # Spacing stays 0 for Devanagari


def test_set_profile_value_keeps_comments(tmp_path, monkeypatch):
    from ytagents import config
    ch = tmp_path / "demo"
    ch.mkdir()
    (ch / "profile.yaml").write_text('name: "x"\nyoutube:\n  channel_id: ""   # fill\n  category_id: 27\ndefault_tags: []\n', encoding="utf-8")
    monkeypatch.setattr(config, "CHANNELS", tmp_path)
    config.set_profile_value("demo", "youtube.channel_id", "UC123")
    config.set_profile_value("demo", "youtube.handle", "@demo")
    txt = (ch / "profile.yaml").read_text(encoding="utf-8")
    assert 'channel_id: "UC123"   # fill' in txt and '  handle: "@demo"' in txt
    import yaml
    d = yaml.safe_load(txt)
    assert d["youtube"]["handle"] == "@demo" and d["default_tags"] == []


def test_secret_from_all_secrets(monkeypatch):
    from ytagents import config
    monkeypatch.setenv("ALL_SECRETS", '{"YT_TOKEN_DEMO": "abc"}')
    monkeypatch.delenv("YT_TOKEN_DEMO", raising=False)
    monkeypatch.setattr(config, "load_env", lambda *a: None)
    assert config.secret("YT_TOKEN_DEMO") == "abc"


def test_set_profile_value_no_blank_gap(tmp_path, monkeypatch):
    from ytagents import config
    ch = tmp_path / "d"; ch.mkdir()
    (ch / "profile.yaml").write_text("youtube:\n  a: 1\n\nother: 2\n", encoding="utf-8")
    monkeypatch.setattr(config, "CHANNELS", tmp_path)
    config.set_profile_value("d", "youtube.b", "x")
    assert (ch / "profile.yaml").read_text(encoding="utf-8") == 'youtube:\n  a: 1\n  b: "x"\n\nother: 2\n'


def test_count_votes_one_per_person():
    from ytagents.series import count_votes, winner
    c = [{"author": "a", "text": "1"}, {"author": "a", "text": "2 bhi"}, {"author": "b", "text": "मेरा वोट 2 है"},
         {"author": "c", "text": "2050 me kya hoga"}, {"author": "d", "text": "option 2!"}, {"author": "e", "text": "nice video"}]
    v = count_votes(c, 2)
    assert v == {"1": 1, "2": 2}
    assert winner({"options": ["शादी", "खाना"], "votes": v}) == "खाना"


def test_poll_card_in_subtitles():
    ass = subtitles.build({"paragraphs": [], "poll_card": {"t": 10, "options": ["शादी", "खाना"]}})
    assert "1 · शादी" in ass and "2 · खाना" in ass


def test_short_ending_asks_like_and_follow():
    from ytagents.shorts import missing_asks
    ok = {"lines": [{"text": "लाइक कीजिए… और Untold Narak को फ़ॉलो कीजिए।"}], "end_text": "Like और Follow करें"}
    assert missing_asks(ok) == []
    old = {"lines": [{"text": "Untold Narak को फ़ॉलो कीजिए।"}], "end_text": "भाग 3 कल • Follow करें"}
    assert missing_asks(old) == ["last spoken line: no like", "end_text: no like"]


def test_outlier_lift_per_format_and_age():
    import datetime as dt
    from ytagents.outliers import iso_seconds, label, score
    assert iso_seconds("PT1M5S") == 65 and iso_seconds("PT2H") == 7200 and iso_seconds("P1DT1S") == 86401
    assert (label(6), label(3), label(1.6), label(1.0)) == ("huge", "strong", "mild", "")
    now = dt.datetime(2026, 12, 13, tzinfo=dt.timezone.utc)
    old = now - dt.timedelta(days=10)
    v = lambda i, views, sec, pub=old: {"id": str(i), "title": str(i), "channel": "c", "views": views,
                                         "seconds": sec, "published": pub}
    vids = [v(1, 1000, 50), v(2, 1000, 50), v(3, 1000, 50), v(4, 9000, 50),
            v(5, 50, 600), v(6, 100, 600), v(7, 100, 600),            # only 3 long videos -> no baseline
            v(8, 99999, 40, now - dt.timedelta(days=1))]              # too young -> left out
    out = {r["id"]: r for r in score(vids, now)}
    assert set(out) == {"1", "2", "3", "4"}
    assert out["4"]["lift"] == 9.0 and out["4"]["label"] == "huge" and out["1"]["baseline"] == 1000


def test_hook_rules_reach_the_script_prompt():
    from ytagents.pipeline import prompt
    h = prompt("hooks")
    assert "Write 5, keep 2" in h and "Story formula" in h
    assert "hook_options" in prompt("script")
