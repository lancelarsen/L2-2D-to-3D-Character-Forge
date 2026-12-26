"""Check an established speaker's timed dialogue before recording. No audio is sent."""

import argparse
import hashlib
import json
import math
import re
from pathlib import Path


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def spoken(text):
    if not isinstance(text, str):
        raise TypeError("Expected a string of dialogue")
    words = re.sub(r"\[[^\[\]]+\]", " ", text)
    if "[" in words or "]" in words:
        raise ValueError("Check the brackets around performance directions")
    return " ".join(words.split())


def seconds(value):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError("Use finite numbers for cue times")
    return value


def check_take(take, voice_id, line):
    if not isinstance(take, dict) or take.get("voice_id") != voice_id:
        raise ValueError("Speaker differs from the selected voice")
    duration = seconds(take.get("seconds"))
    cues = take.get("transcript")
    if not isinstance(cues, list) or not cues:
        raise ValueError("Expected a timed transcript")
    end = 0
    words, gaps = [], []
    for i, cue in enumerate(cues, 1):
        if not isinstance(cue, dict):
            raise TypeError(f"Invalid cue {i}")
        start, stop = seconds(cue.get("start")), seconds(cue.get("end"))
        if not end <= start < stop <= duration:
            raise ValueError(f"Cue {i} is reversed, overlapping or outside the take")
        text = spoken(cue.get("text"))
        if not text:
            raise ValueError(f"Expected spoken words in cue {i}")
        words.append(text)
        if i > 1:
            gaps.append(round(start - end, 4))
        end = stop
    if line is not None and " ".join(words) != " ".join(line.split()):
        raise ValueError("Planned words or punctuation differ from the supplied line")
    return {"cues": len(cues), "planned_gaps_s": gaps, "planned_tail_s": round(duration - end, 4)}


def check(voice_file, script_file, line=None):
    voice = read_json(voice_file)
    identity = voice.get("voice_id") if isinstance(voice, dict) else None
    if not isinstance(identity, str) or not identity.strip():
        raise ValueError("Missing selected voice ID")
    if "reference_sha256" in voice:
        ref = voice.get("reference")
        if not isinstance(ref, str) or not ref:
            raise ValueError("Missing selected reference path")
        original = (voice_file.parent / ref).read_bytes()
        if hashlib.sha256(original).hexdigest() != voice["reference_sha256"]:
            raise ValueError("Selected reference audio has changed")
    takes = read_json(script_file)
    if isinstance(takes, dict):
        takes = [takes]
    if not isinstance(takes, list) or not takes:
        raise ValueError("Expected one take or a list of takes")
    report = []
    for i, take in enumerate(takes, 1):
        try:
            report.append(check_take(take, identity, line))
        except (TypeError, ValueError) as error:
            raise ValueError(f"Take {i}. {error}") from error
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("voice", type=Path, help="Private selection record with voice_id")
    parser.add_argument("script", type=Path, help="One timed take or a list for the same speaker")
    parser.add_argument("--line", help="Expected spoken text for each reading of one line")
    args = parser.parse_args()
    try:
        print(json.dumps(check(args.voice, args.script, args.line), indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
