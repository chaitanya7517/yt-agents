import json
import os
import time

import pytest

from ytagents import config, inbox


@pytest.fixture
def repo(tmp_path, monkeypatch):
    for ch in ("old", "dadi", "narak"):
        (tmp_path / "channels" / ch).mkdir(parents=True)
        (tmp_path / "channels" / ch / "profile.yaml").write_text("name: x")
    (tmp_path / "dl").mkdir()
    monkeypatch.setattr(config, "CHANNELS", tmp_path / "channels")
    monkeypatch.setattr(config, "EPISODES", tmp_path / "episodes")
    monkeypatch.setattr(inbox, "EPISODES", tmp_path / "episodes")
    monkeypatch.setattr(inbox, "INBOX", tmp_path / "inbox")
    monkeypatch.setattr(inbox, "DOWNLOADS", tmp_path / "dl")
    return tmp_path


def put(path, data=b"x", age=10):
    path.write_bytes(data)
    t = time.time() - age
    os.utime(path, (t, t))


def test_match_names():
    assert inbox.match("E6_C1_SOAP", "ep06-bath", []) == (1, "E6_C1_SOAP")
    assert inbox.match("ep02_I03_BUS (1)", "ep02-bus", ["I03_BUS"]) == (2, "I03_BUS")
    assert inbox.match("ep16_part1", "ep06-bath", [])[0] == 0
    assert inbox.match("E60_X", "ep06-bath", [])[0] == 0
    assert inbox.match("S02_NO_WORDS", "s002-yam", [])[0] == 0
    assert inbox.match("S002_final", "s002-yam", [])[0] == 1


def test_two_channels_at_once(repo):
    inbox.start("old", "ep06-bath", 1)
    inbox.start("dadi", "ep02-bus", 1)
    for n in ("E6_A.png", "ep06_part1.wav", "ep02_I1.png", "holiday.jpg"):
        put(repo / "dl" / n)
    put(repo / "dl" / "ep06_old.png", age=7200)  # before the episode started
    put(repo / "dl" / "ep06_busy.png", age=0)    # still being written
    saved, unknown = inbox.collect()
    assert sorted(saved) == ["dadi/ep02-bus/images/ep02_I1.png", "old/ep06-bath/audio/ep06_part1.wav",
                             "old/ep06-bath/images/E6_A.png"]
    assert unknown == ["holiday.jpg"]
    assert inbox.collect()[0] == []              # nothing twice
    assert (repo / "dl" / "E6_A.png").exists()   # Downloads untouched


def test_same_number_in_two_channels_is_not_guessed(repo):
    inbox.start("old", "ep02-a", 1)
    inbox.start("dadi", "ep02-b", 1)
    put(repo / "dl" / "ep02_part1.wav")
    assert inbox.collect() == ([], ["ep02_part1.wav (fits dadi and old)"])


def test_new_episode_empties_only_its_inbox_and_keeps_files(repo):
    inbox.start("old", "ep06-bath", 1)
    inbox.start("dadi", "ep02-bus", 1)
    put(repo / "dl" / "ep06_A.png")
    put(repo / "dl" / "ep02_B.png")
    inbox.collect()
    put(repo / "inbox/old/images/by_hand.png", age=0)  # dropped seconds before the switch
    inbox.start("old", "ep07-next")
    assert inbox._media(repo / "inbox/old/images") == []
    assert len(inbox._media(repo / "inbox/dadi/images")) == 1
    assert {p.name for p in (repo / "episodes/old/ep06-bath/images").iterdir()} == {"ep06_A.png", "by_hand.png"}
    assert inbox.collect()[0] == []


def test_redownload_replaces_but_newer_edit_stays(repo):
    inbox.start("old", "ep06-bath", 1)
    dst = repo / "episodes/old/ep06-bath/images/ep06_A.png"
    put(repo / "dl" / "ep06_A.png", b"one", 60)
    inbox.collect()
    put(repo / "dl" / "ep06_A (1).png", b"two", 30)
    inbox.collect()
    assert dst.read_bytes() == b"two"
    dst.unlink()
    put(dst, b"edited", 5)
    inbox.collect()
    assert dst.read_bytes() == b"edited"


def test_short_newest_take_is_voice(repo):
    inbox.start("narak", "s002-yam", 1)
    ep = repo / "episodes/narak/s002-yam"
    (ep / "short.json").write_text(json.dumps({"lines": [{"img": "S02_X"}]}))
    put(repo / "dl" / "S002_final.wav", b"slow", 60)
    put(repo / "dl" / "S002_fast.wav", b"fast", 30)
    put(repo / "dl" / "S02_X.png")
    inbox.collect()
    assert (ep / "audio/voice.wav").read_bytes() == b"fast"
    assert (ep / "images/S02_X.png").exists()
    assert inbox.collect()[0] == []


def test_wrong_channel_stops(repo):
    with pytest.raises(SystemExit):
        inbox.start("typo", "ep01-x")
