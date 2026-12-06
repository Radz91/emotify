#!/usr/bin/env python3
"""Emotify: estimate the emotional tone of English text with a word list.

No machine learning, no network, no third-party packages: the text is split
into words, each word is looked up in lexicon.py, and the matches are counted
per emotion (joy, sadness, anger, anxiety, neutral).

Usage:
    python emotify.py "I am so happy today"
    python emotify.py --file notes.txt
    echo "I am worried" | python emotify.py
"""

import argparse
import json
import re
import sys

from lexicon import LEXICON, NEGATIONS

EMOTIONS = list(LEXICON)          # display order
EMOTIONAL = [e for e in EMOTIONS if e != "neutral"]

# A negation word affects emotion words up to this many words after it,
# but never across punctuation: "not happy" / "not very happy" are negated,
# "not bad. I am happy" is not.
NEGATION_WINDOW = 3

# Suffixes tried, in order, when a word is not in the lexicon as written.
SUFFIXES = ("ing", "ly", "es", "ed", "s")

CLAUSE_SPLIT = re.compile(r"[.,;:!?()\[\]\"\n]+")
WORD = re.compile(r"[a-z]+(?:'[a-z]+)?")

# Reverse index: word -> emotion.
WORD_TO_EMOTION = {
    word: emotion for emotion, words in LEXICON.items() for word in words
}


def lookup(word):
    """Return the emotion for a word, trying a few simple suffix strips."""
    if word in WORD_TO_EMOTION:
        return WORD_TO_EMOTION[word], word
    for suffix in SUFFIXES:
        if word.endswith(suffix):
            base = word[: -len(suffix)]
            candidates = [base]
            if suffix == "ed":
                candidates.append(base + "e")      # "celebrated" -> "celebrate"
            for cand in candidates:
                if len(cand) >= 3 and cand in WORD_TO_EMOTION:
                    return WORD_TO_EMOTION[cand], cand
    return None, None


def is_negation(word):
    return word in NEGATIONS or word.endswith("n't")


def tokenize(text):
    """Split text into clauses, and each clause into lowercase words."""
    text = text.lower().replace("’", "'").replace("‘", "'")
    return [WORD.findall(clause) for clause in CLAUSE_SPLIT.split(text)]


def analyze(text):
    """Analyze text and return a dict with scores, shares and matches.

    Keys:
        scores    -- {emotion: number of matching words}
        shares    -- {emotion: fraction of all matched words, 0..1}
        dominant  -- list of the top emotions (more than one on a tie)
        matches   -- [(word as written, emotion), ...] in text order
        negated   -- [(word as written, emotion), ...] ignored due to negation
        words     -- total number of words in the text
    """
    scores = {e: 0 for e in EMOTIONS}
    matches, negated = [], []
    total_words = 0

    for clause in tokenize(text):
        last_negation = None      # index of the most recent negation word
        for i, word in enumerate(clause):
            total_words += 1
            if is_negation(word):
                last_negation = i
                continue
            emotion, _ = lookup(word)
            if emotion is None:
                continue
            if last_negation is not None and i - last_negation <= NEGATION_WINDOW:
                negated.append((word, emotion))
                continue
            scores[emotion] += 1
            matches.append((word, emotion))

    matched = sum(scores.values())
    shares = {e: (scores[e] / matched if matched else 0.0) for e in EMOTIONS}

    # Emotional words win over neutral ones; with no emotional words the
    # tone is neutral.
    best = max(scores[e] for e in EMOTIONAL)
    if best > 0:
        dominant = [e for e in EMOTIONAL if scores[e] == best]
    else:
        dominant = ["neutral"]

    return {
        "scores": scores,
        "shares": shares,
        "dominant": dominant,
        "matches": matches,
        "negated": negated,
        "words": total_words,
    }


def format_report(result, bar_width=20):
    """Return a human-readable, ASCII-only report for an analyze() result."""
    lines = []
    dominant = result["dominant"]
    label = " / ".join(dominant)
    if len(dominant) > 1:
        label += "  (tie)"
    lines.append(f"Dominant emotion: {label}")
    lines.append("")

    top = max(result["scores"].values()) or 1
    for emotion in EMOTIONS:
        score = result["scores"][emotion]
        share = result["shares"][emotion] * 100
        bar = "#" * round(bar_width * score / top)
        lines.append(f"  {emotion:<8} {bar:<{bar_width}} {score:>3}  ({share:5.1f}%)")

    lines.append("")
    if result["matches"]:
        found = ", ".join(f"{w} ({e})" for w, e in result["matches"])
        lines.append(f"Matched words: {found}")
    else:
        lines.append("Matched words: none")
    if result["negated"]:
        skipped = ", ".join(f"{w} ({e})" for w, e in result["negated"])
        lines.append(f"Negated (ignored): {skipped}")
    lines.append(f"Words analyzed: {result['words']}")
    return "\n".join(lines)


def to_json(result):
    data = dict(result)
    data["matches"] = [{"word": w, "emotion": e} for w, e in result["matches"]]
    data["negated"] = [{"word": w, "emotion": e} for w, e in result["negated"]]
    data["shares"] = {e: round(s, 4) for e, s in result["shares"].items()}
    return json.dumps(data, indent=2)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="emotify",
        description="Estimate the emotional tone of English text "
                    "(joy, sadness, anger, anxiety, neutral) from a word list.",
    )
    parser.add_argument("text", nargs="*", help="text to analyze (default: read stdin)")
    parser.add_argument("-f", "--file", help="read the text from a UTF-8 file")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    args = parser.parse_args(argv)

    if args.file and args.text:
        parser.error("give either text or --file, not both")

    if args.file:
        try:
            with open(args.file, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError as exc:
            parser.error(f"cannot read file: {exc}")
    elif args.text:
        text = " ".join(args.text)
    else:
        if sys.stdin.isatty():
            print("Type or paste text, then press Ctrl+D (Ctrl+Z then Enter on Windows):",
                  file=sys.stderr)
        text = sys.stdin.read()

    result = analyze(text)
    print(to_json(result) if args.json else format_report(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
