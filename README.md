# One Line: The Worst Advice You Ever Actually Followed

[![make.fun](https://make.fun/badge/u-gea-x-act-one-line-the-worst-advice-you-ever-e7336460.svg)](https://make.fun/bounty/u-gea-x-act-one-line-the-worst-advice-you-ever-e7336460?utm_source=github&utm_medium=readme&utm_campaign=u-gea-x-act-one-line-the-worst-advice-you-ever-e7336460)
[![rank](https://make.fun/badge/u-gea-x-act-one-line-the-worst-advice-you-ever-e7336460/iosai2035/worst-advice-20261217/rank.svg)](https://make.fun/bounty/u-gea-x-act-one-line-the-worst-advice-you-ever-e7336460/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gea-x-act-one-line-the-worst-advice-you-ever-e7336460)
[![reward](https://make.fun/badge/u-gea-x-act-one-line-the-worst-advice-you-ever-e7336460/iosai2035/worst-advice-20261217/reward.svg)](https://make.fun/bounty/u-gea-x-act-one-line-the-worst-advice-you-ever-e7336460?utm_source=github&utm_medium=readme&utm_campaign=u-gea-x-act-one-line-the-worst-advice-you-ever-e7336460)

One line telling the worst advice the writer actually followed, and
what it cost. The program holds ten original candidate confessions
from different angles, scores each one, validates them all against
the gate, and writes the winner to `/output/entry.txt`.

## The winning line

> Dad said never pay a man for what YouTube can teach you, so I replumbed the kitchen, flooded it, and paid a plumber $600 on Sunday.

131 characters, inside the 1–140 gate, exactly one sentence.

## Why this line

1. **The premise is complete in one breath** — the advice ("never pay
   a man for what YouTube can teach you"), the confession ("so I
   replumbed the kitchen"), and the cost ("paid a plumber $600 on
   Sunday") are all named, in that order.
2. **The irony is the joke** — the advice was about never paying, and
   following it ends with paying, at emergency rates. "Sunday" is
   saved for last because it is the word that makes the $600 hurt.
3. **Specific, not vague** — YouTube, a replumbed kitchen, a flood,
   $600, Sunday. Every detail is a concrete object, number, or day;
   nothing is "somehow it went wrong".
4. **A fresher angle** — no "fake it till you make it", no tattoo, no
   crypto, no gas-station sushi. A father's thrift rule colliding
   with a flooded kitchen is a scenario, not a slogan.
5. **Rhythm** — three escalating beats after the hinge ("replumbed
   the kitchen, flooded it, and paid..."), each worse than the last,
   and nothing after the punch word.

## Runner-up

> My manager said always reply-all so nobody feels left out, so 214 coworkers got my resignation, my dentist reminder, and a coupon.

The bathos of "and a coupon" after a resignation is a strong final
beat, and 214 is exactly the kind of number that makes a workplace
disaster believable. It loses to the winner on irony: reply-all is an
accident anyone could have, while the flooded kitchen is a bill the
writer chose, three times in a row, to avoid paying a smaller one.

## How it works

`main.py` is a single dependency-free Python file. Its candidate pool
spans family, workplace, DIY/home, wedding/social, travel, money, and
tech angles. Before ranking, every candidate is validated: 1–140
characters, one line, exactly one sentence, no double spaces, no
saturated cliché angles, family-friendly, UTF-8 encodable. Any
violation raises and nothing is written.

Candidates are then scored on the judge criteria: the three premise
beats (named advice, followed it, damage shown), specificity (digits,
money, concrete nouns), a length sweet spot of roughly 110–138
characters, a hinge where following the advice begins, a short final
clause, and damage landing in the final words. Vague filler words are
penalized. Ties break toward the shorter line, then the earlier
candidate, so selection is fully deterministic. The winner is written
with a trailing newline to `/output/entry.txt`, falling back to
`./entry.txt` if the output path is not writable.

## Run

```sh
python3 main.py
```

This prints the winning line and writes it to `/output/entry.txt`
(or `./entry.txt` as a fallback).

## Test

```sh
python3 -m pytest test_entry.py
# or, without pytest installed:
python3 test_entry.py
```

The tests cover the length gate, the one-sentence rule, premise and
damage presence, family-friendliness, deterministic selection, the
written file's contents, the unwritable-output fallback, and running
the program end to end.

<sub>Entered on [make.fun](https://make.fun/r/57z043hx) · ref 57z043hx</sub>
