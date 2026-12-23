"""Check answer sentences against reference sentences using lexical overlap."""
import re
import sys
from pathlib import Path

STOP = set("a an the is are was were be been being of to in on at for and or it its this that as by with".split())
NEG = {"not", "no", "never", "neither", "nor", "without"}


def sentences(text):
    # Remove list markers at the start of lines before splitting sentences.
    text = re.sub(r"(?m)^[ \t]*\d+[.)][ \t]+", "", text)
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]


def features(sentence):
    # Normalize contractions so "isn't" carries the same negation as "not".
    text = sentence.lower().replace("\u2019", "'")
    text = re.sub(r"\bcannot\b|\bcan['\u2019]t\b", "can not", text)
    text = re.sub(r"n['\u2019]t\b", " not", text)
    text = re.sub(r"\byou\b", "customers", text)
    text = re.sub(r"\bcan\b", "may", text)
    numbers = set(re.findall(r"\b\d+(?:\.\d+)?\b", text))
    words = set(re.findall(r"[a-z]+", text)) - STOP
    return words - NEG, numbers, words & NEG


def compare(claim, reference):
    a, nums_a, neg_a = features(claim)
    b, nums_b, neg_b = features(reference)
    # Jaccard overlap ranks candidates. Numeric or negation differences
    # prevent support even when every other word matches.
    score = len(a & b) / len(a | b) if a | b else 0
    if nums_a != nums_b or bool(neg_a) != bool(neg_b):
        return score, "unsupported"
    if score >= 0.8:
        label = "supported"
    elif score >= 0.4:
        label = "partial"
    else:
        label = "unsupported"
    return score, label


def check(reference, answer):
    refs = sentences(reference)
    for claim in sentences(answer):
        # Prefer a supported candidate on equal overlap; keep first on ties.
        matches = [(compare(claim, ref), ref) for ref in refs]
        if matches:
            (score, label), closest = max(
                matches, key=lambda m: (m[0][0], m[0][1] == "supported")
            )
            yield claim, label, closest
        else:
            yield claim, "unsupported", ""


def main():
    if len(sys.argv) != 3:
        print("Usage: python check.py REFERENCE_FILE ANSWER_FILE", file=sys.stderr)
        return 2
    try:
        reference, answer = (Path(p).read_text(encoding="utf-8-sig") for p in sys.argv[1:])
    except (OSError, UnicodeError) as exc:
        print(exc, file=sys.stderr)
        return 1
    for claim, label, closest in check(reference, answer):
        print(f"{label}: {claim}\n  Reference: {closest or '(none)'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
