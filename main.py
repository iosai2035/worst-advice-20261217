#!/usr/bin/env python3
"""One Line: The Worst Advice You Ever Actually Followed.

A deterministic, stdlib-only scored generator.  It holds original
candidate confessions from different angles (family, workplace, DIY,
wedding/social, travel, money, tech), validates every one against the
competition gate, scores each on the craft that makes a one-liner land
on first read -- a named piece of advice, the act of following it, a
concrete cost, specific details instead of abstractions, a late hinge
before the punch, and a length sweet spot -- and writes the winner to
/output/entry.txt.

Craft rules applied (from one-liner research): the setup builds an
expectation, the punchline breaks it; the funniest, most surprising
word goes last; every word that does not serve the twist is cut;
specific numbers and objects beat vague claims; a self-deprecating
confession ("I actually did this") beats a complaint about someone
else.  Saturated angles hundreds of entrants will use -- "fake it till
you make it", "just be yourself", "follow your passion", "sleep on
it", bad haircuts, tattoos, crypto, gas-station sushi -- are absent
from the pool entirely, so the winner has to be a fresher scenario.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

MAX_CHARS = 140
MIN_CHARS = 1
OUTPUT_PATH = Path("/output/entry.txt")
FALLBACK_PATH = Path("./entry.txt")

# ---------------------------------------------------------------- pool
# (angle, line).  Every line is original, family-friendly, exactly one
# sentence, and structured the same way: somebody gave the advice, I
# followed it, and the concrete damage lands in the final words.
CANDIDATES: tuple[tuple[str, str], ...] = (
    (
        "family / DIY",
        "Dad said never pay a man for what YouTube can teach you, so I "
        "replumbed the kitchen, flooded it, and paid a plumber $600 "
        "on Sunday.",
    ),
    (
        "family / cooking",
        "Grandma said real cooks never measure, so I seasoned by heart "
        "and served 12 guests a birthday cake that tasted exactly like soup.",
    ),
    (
        "workplace",
        "My mentor said be brutally honest in reviews, so I called my "
        "boss's slides a hostage situation and got promoted to unemployed.",
    ),
    (
        "workplace / email",
        "My manager said always reply-all so nobody feels left out, so "
        "214 coworkers got my resignation, my dentist reminder, and a coupon.",
    ),
    (
        "wedding / social",
        "A friend said a wedding is the perfect place to meet someone, "
        "so I brought my ex as my plus-one and met her new boyfriend "
        "at table 6.",
    ),
    (
        "travel",
        "My sister said pack light, you can buy anything there, so I "
        "landed in Iceland in January and bought a $240 coat to match "
        "my sandals.",
    ),
    (
        "money",
        "My uncle said always buy the extended warranty, so my $19 "
        "toaster is insured until 2031 and my uninsured car died in "
        "the driveway.",
    ),
    (
        "tech / backups",
        "IT said free up space by deleting old backups, so I did, and "
        "9 years of photos now live only in my memory and one blurry "
        "screenshot.",
    ),
    (
        "DIY / home",
        "A hardware clerk said caulk fixes everything, so I sealed the "
        "shower, the window, and eventually my own wedding ring to the sink.",
    ),
    (
        "tech / passwords",
        "Dad said make passwords you can remember, so mine was our dog's "
        "name, and a stranger in Ohio remembered it too and ordered a boat.",
    ),
)

# Words that mark the three premise beats the judge looks for.
ADVICE_MARKERS = ("said", "told me", "swore", "insisted")
# "so I ...", "and I ...", "so mine ...", "so 214 coworkers ..." --
# the confession beat where the writer admits following the advice.
FOLLOW_PATTERN = re.compile(r"\b(?:so|and) (?:I|mine|\d+)\b")
DAMAGE_WORDS = (
    "paid", "$600", "sunday", "soup", "unemployed", "resignation",
    "boyfriend", "$240", "died", "blurry", "sink", "boat", "coupon",
    "sandals",
)
# Concrete nouns/objects: specificity the scorer can count.
CONCRETE_NOUNS = (
    "youtube", "kitchen", "plumber", "sunday", "guests", "birthday",
    "cake", "soup", "boss", "slides", "coworkers", "resignation",
    "dentist", "coupon", "wedding", "boyfriend", "table", "iceland",
    "sandals", "coat", "january", "toaster", "car", "driveway",
    "photos", "memory", "screenshot", "shower", "window", "ring",
    "sink", "dog", "ohio", "boat", "heart",
)
VAGUE_WORDS = ("somehow", "stuff", "things", "whatever", "basically")
BANNED_PHRASES = (
    "fake it", "be yourself", "follow your passion", "sleep on it",
    "haircut", "tattoo", "crypto", "sushi", "hard to get",
)
PROFANITY = ("damn", "hell", "shit", "fuck", "bitch", "asshole", "bastard")


def validate_candidate(line: str) -> None:
    """Raise ValueError unless *line* passes the competition gate."""
    if not isinstance(line, str):
        raise ValueError("candidate must be a string")
    if not (MIN_CHARS <= len(line) <= MAX_CHARS):
        raise ValueError(f"length {len(line)} outside 1-{MAX_CHARS}")
    if not line.strip():
        raise ValueError("candidate is only whitespace")
    if line != line.strip():
        raise ValueError("candidate has leading/trailing whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("candidate is not one line")
    if "  " in line:
        raise ValueError("candidate has a double space")
    # Exactly one sentence: one terminal period, no other terminators.
    if not line.endswith(".") or line.count(".") != 1:
        raise ValueError("candidate must be one sentence ending in '.'")
    if "!" in line or "?" in line:
        raise ValueError("candidate must be one plain sentence")
    lowered = line.lower()
    for phrase in BANNED_PHRASES:
        if phrase in lowered:
            raise ValueError(f"saturated angle present: {phrase!r}")
    for word in PROFANITY:
        if re.search(rf"\b{word}\b", lowered):
            raise ValueError(f"not family-friendly: {word!r}")
    line.encode("utf-8")  # gate requires UTF-8; raises if impossible


def score_candidate(line: str) -> float:
    """Score a validated line; higher is funnier by the judge criteria."""
    validate_candidate(line)
    lowered = line.lower()
    score = 0.0

    # (1) Premise: named advice + I followed it + damage shown.
    if any(marker in line for marker in ADVICE_MARKERS):
        score += 3.0
    if FOLLOW_PATTERN.search(line):
        score += 3.0
    if any(word in lowered for word in DAMAGE_WORDS):
        score += 3.0
    # The cost should land late, ideally as the very last word, so
    # nothing trails after the punch.
    tail = lowered[-45:]
    if any(word in tail for word in DAMAGE_WORDS):
        score += 1.5
    final_word = re.sub(r"[^a-z0-9$]", "", lowered.rsplit(" ", 1)[-1])
    if final_word in DAMAGE_WORDS or final_word in CONCRETE_NOUNS:
        score += 1.5

    # (3) Specificity: digits, money, and concrete objects, capped so
    # a noun pile-up cannot beat a clean joke.
    numbers = len(re.findall(r"\d+", line))
    score += min(numbers, 2) * 1.5
    if "$" in line:
        score += 1.0
    concrete = sum(1 for noun in CONCRETE_NOUNS if noun in lowered)
    score += min(concrete, 5) * 0.8

    # (5) Length sweet spot: long enough for setup + cost, short
    # enough that nothing drags.  Length alone earns nothing.
    length = len(line)
    if 110 <= length <= 138:
        score += 3.0
    elif 95 <= length < 110 or 138 < length <= 140:
        score += 1.5
    else:
        score += max(0.0, 1.5 - (95 - length) / 30.0)

    # (2)+(5) Hinge: the turn is where following the advice begins
    # ("so I ..."), not the last comma -- quoted advice often carries
    # its own comma.  The setup should be the shorter half, and the
    # final clause (after a late comma, else after the last "and")
    # should be short so the punch word lands last, nothing after it.
    follow = FOLLOW_PATTERN.search(line)
    if follow:
        ratio = follow.start() / length
        if 0.32 <= ratio <= 0.58:
            score += 2.0
        elif 0.24 <= ratio < 0.32 or 0.58 < ratio <= 0.68:
            score += 1.0
    last_comma = line.rfind(",")
    if last_comma > length * 0.4:
        final_clause = line[last_comma + 1:]
    elif " and " in line:
        final_clause = line.rsplit(" and ", 1)[1]
    else:
        final_clause = line
    if 3 <= len(final_clause.split()) <= 8:
        score += 1.5

    # Vagueness is the opposite of the brief.
    score -= sum(1.0 for word in VAGUE_WORDS if word in lowered)
    return round(score, 4)


def select_line(
    candidates: tuple[tuple[str, str], ...] = CANDIDATES,
) -> str:
    """Deterministically return the highest-scoring candidate line.

    Ties break toward the shorter line, then the earlier candidate, so
    the result never depends on dict order, hashing, or randomness.
    """
    if not candidates:
        raise ValueError("no candidates to select from")
    seen: set[str] = set()
    ranked: list[tuple[float, int, int, str]] = []
    for index, (_angle, line) in enumerate(candidates):
        validate_candidate(line)
        if line in seen:
            raise ValueError(f"duplicate candidate: {line!r}")
        seen.add(line)
        ranked.append((-score_candidate(line), len(line), index, line))
    ranked.sort()
    return ranked[0][3]


def write_entry(
    line: str,
    output_path: Path = OUTPUT_PATH,
    fallback_path: Path = FALLBACK_PATH,
) -> Path:
    """Write *line* plus a newline; fall back if the output is unwritable."""
    validate_candidate(line)
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(line + "\n", encoding="utf-8")
        return output_path
    except OSError:
        fallback_path.write_text(line + "\n", encoding="utf-8")
        return fallback_path


def main() -> int:
    line = select_line()
    written = write_entry(line)
    print(line)
    print(f"({len(line)} characters, written to {written})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
