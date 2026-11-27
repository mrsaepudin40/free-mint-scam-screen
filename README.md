# free-mint-scam-screen

[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Python 3](https://img.shields.io/badge/python-3-blue)](scripts/screen.py)
[![API key: not required](https://img.shields.io/badge/API%20key-not%20required-brightgreen)](reference/scam-rules.md)

Screen a free-mint or airdrop offer for scam red flags before
any wallet connects: a risk score from **0 to 100** and a
verdict of **LOOKS SAFE**, **CAUTION**, or **DO NOT CONNECT**,
with every flag listed and explained.

## What it does

Feed it an offer snapshot (a JSON file in the format in
`reference/scam-rules.md`) and it returns a screen report
with one verdict.

- **Hard blockers end it at once.** A seed phrase, a private
  key, funds sent to claim something "free", or a file to
  download means DO NOT CONNECT, whatever the score.
- **Every flag is shown with its weight and reason.** The
  user sees exactly what is wrong with the offer, not just a
  number.
- **Unknown is unknown, not a guess.** A contract whose
  verification status was not checked scores as unknown, and
  the report says to check it on the explorer first.
- **Green flags count too.** A verified contract, a link that
  matches the project's official channel, and an official
  source lower the score.
- **A safe verdict is not a guarantee.** LOOKS SAFE means no
  red flag was found in the supplied facts — the report still
  says to verify the contract and use a fresh wallet first.

## Run it

```bash
python3 scripts/screen.py --input offer.json --output screen.json
```

Python 3, standard library only. No network calls, no API key,
nothing to install. The screener is pure scoring on the
input's own facts, so it works for any free-mint or airdrop
offer the snapshot names. `examples/sample-offer-safe.json`
is an invented snapshot for testing; its screen report is in
`examples/sample-screen-safe.json`. Sample data is clearly
labelled and is not a real offer.

## Files

- `SKILL.md` — the agent skill: the full workflow for
  gathering an offer snapshot, running the screener,
  presenting the screen, and connecting with verification.
- `scripts/screen.py` — the complete screener in
  dependency-free Python 3.
- `reference/scam-rules.md` — the offer schema, the hard
  blockers, the flag weights, and the verdict bands.
- `examples/` — three sample snapshots and their exact screen
  reports: LOOKS SAFE (0/100), CAUTION (40/100), and
  DO NOT CONNECT (100/100, 2 hard blockers).

## Honest limits

The screener scores the facts in the snapshot; the facts it
depends on (what the offer asks, where it came from, whether
the link matches the official channel, whether the contract
is verified) are the agent's job and must be fresh from the
offer page, the project's official channel, and the block
explorer. The skill never connects, signs, approves, or pays
anything without the user's explicit instruction for that
exact action. A LOOKS SAFE verdict is not a promise the offer
is safe.
