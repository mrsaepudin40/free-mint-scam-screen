---
name: free-mint-scam-screen
description: Screen a free-mint or airdrop offer for scam red flags before any wallet connects — risk score 0-100 and a LOOKS SAFE, CAUTION, or DO NOT CONNECT verdict from the facts in the offer.
summary: Check a free mint or airdrop offer against scam red flags and say whether to connect, proceed with caution, or walk away.
version: 1.0.0
tags:
  - free-mint
  - airdrop
  - scam
  - security
  - screening
  - crypto
  - onchain
keywords:
  - free mint scam
  - airdrop scam
  - drainer
  - phishing
  - red flags
  - wallet safety
use_cases:
  - Screen a free-mint link from Telegram or X before connecting a wallet
  - Check whether an airdrop offer asking for a seed phrase or funds is a scam
  - Decide if a mint offer is safe enough to check with a fresh empty wallet
  - Explain to a user exactly which red flags an offer carries
docs_url: https://github.com/mrsaepudin40/free-mint-scam-screen
---

# Free Mint Scam Screen

Screen a free-mint or airdrop offer for scam red flags before
any wallet connects: a risk score from 0 to 100 and a verdict
of LOOKS SAFE, CAUTION, or DO NOT CONNECT, with every flag
listed and explained.

Use this skill when the user asks whether a free mint or
airdrop link is safe, whether to connect a wallet to a mint
site, whether an offer asking for a seed phrase, funds, or an
approval is legitimate, or what is wrong with a suspicious
offer.

Do NOT use it to verify a contract's code, to predict whether
a mint will sell out, or to value a minted NFT. A LOOKS SAFE
verdict is not a guarantee: a verified contract can still be
malicious, and an official channel can be hacked.

## What this skill does NOT do

This skill never connects a wallet, signs, approves, or pays
anything on its own. Every state-changing action — a wallet
connection, a signature, an approval, a mint — needs the
user's explicit instruction for that exact action, on that
site, at that offer. A screen report is not an instruction to
connect. A LOOKS SAFE verdict is not an instruction to
connect.

It never fetches the offer URL itself and never checks a
contract on its own. The facts in the snapshot — what the
offer asks, where it came from, whether the link matches the
official channel, whether the contract is verified — are
gathered by the agent from the page, the project's official
channel, and the block explorer; the screener only scores the
facts in the input file.

## Requirements

Python 3, a terminal, and read and write access to the working
files. No network calls, no API key, nothing to install. The
screener is `scripts/screen.py`, standard library only,
self-contained. The offer facts in the input are gathered by
the agent from the offer itself; the screener only does the
scoring on the numbers in the input file.

## Workflow

### 1. Gather the offer snapshot

Ask for the offer link and where it came from, then build one
JSON object in the format in `reference/scam-rules.md`:

- `offer_name`: the offer as named in the post or page.
- `url`: the exact link in the offer.
- `source`: where it arrived from — `official_channel`,
  `community_post`, `dm`, `ad`, or `unknown`.
- `asks`: what the offer asks the claimer to do — a list from
  `connect_wallet`, `sign_message`, `approve_token`,
  `send_funds`, `pay_mint_fee`, `enter_seed`,
  `enter_private_key`, `kyc_id`, `download_file`,
  `install_app`.
- `claims`: what the offer promises — a list from `free_mint`,
  `guaranteed_profit`, `double_your_money`,
  `celebrity_endorsement`, `limited_time`.
- `contract_verified`: `true`, `false`, or `null` when
  unknown.
- `official_link_matches`: `true`, `false`, or `null` when
  it could not be confirmed.
- `domain_age_days`: age of the offer domain in days, or
  `null` when unknown.

Open the link and read what it actually asks before writing
the snapshot. Compare the link with a link posted by the
project's own official channel — a lookalike domain is the
most common mint scam. Check the contract on the block
explorer when the page names one. When a fact cannot be
confirmed, put `null`, not a guess. When the user has no real
offer yet, offer `examples/sample-offer-safe.json` as a test
first, and say clearly that it is invented sample data, not a
real offer.

Refuse a snapshot that is not JSON, or that lacks
`offer_name`, `url`, `source`, or `asks`. Never invent what an
offer asks, where it came from, or whether its contract is
verified.

### 2. Run the screener

Run the screener from the skill folder. It writes a screen
report and prints the verdict.

```bash
python3 scripts/screen.py --input offer.json --output screen.json
```

The screener reads only the input file given on the command
line. It makes no network calls and reads no other file. If
it exits with an error, report the error exactly and do not
hand-write a screen report to replace it.

### 3. Present the screen and get the go-ahead

Report the screen before any wallet connects:

- The verdict: LOOKS SAFE, CAUTION, or DO NOT CONNECT, with
  the score.
- Every hard blocker, when there is one: a seed phrase, a
  private key, funds sent to claim, or a file download.
- Every weighted flag, with its weight and reason, so the user
  sees exactly what is wrong with the offer.
- The green flags, when there are any, so the user sees what
  checked out.
- The recommendation for the verdict.

A DO NOT CONNECT verdict means stop: do not connect a wallet,
do not sign anything, do not send funds, and do not download
anything from the offer. Report and block the source. A
CAUTION verdict means do not connect the main wallet — any
further check uses a fresh empty wallet, every signature is
read before signing, and no unlimited approval is given. A
LOOKS SAFE verdict still means verify the contract on the
explorer, confirm the link on the official channel, and use a
fresh wallet for the first interaction. Get the user's
explicit go-ahead before connecting any wallet, even for a
screen that says LOOKS SAFE.

### 4. Connect and verify

After the user's explicit instruction to connect, connect
only the wallet the user named, read every signature before
signing it, and never approve an unlimited spend. Then read
the result back — the wallet connected, the mint received —
and confirm it. When a connection fails, a signature looks
different from what the page described, or an approval asks
for more than the mint needs, stop, report the reason, and do
not retry by changing the inputs. Never mark a mint done from
the attempt alone.

## Files

- `SKILL.md` — this workflow.
- `scripts/screen.py` — the complete screener in
  dependency-free Python 3. Run it as shown above. It takes
  `--input` and `--output`.
- `reference/scam-rules.md` — the offer snapshot schema, the
  hard blockers, the flag weights, and the verdict bands.
- `examples/sample-offer-safe.json` — an invented offer
  modelled on a real checked whitelist signup. Its screen
  report is in `examples/sample-screen-safe.json`.
- `examples/sample-offer-risky.json` — an invented offer that
  asks for a token approval with countdown pressure. Its
  screen report is in `examples/sample-screen-risky.json`.
- `examples/sample-offer-scam.json` — an invented DM offer
  asking for a seed phrase and funds. Its screen report is
  in `examples/sample-screen-scam.json`.

## Provenance

Built from proven free-mint practice: never share a seed
phrase or private key; never send funds to claim something
free; compare every mint link against the project's official
channel before connecting; check the contract on the explorer;
and use a fresh wallet for the first interaction with any new
mint site. Two real cases behind the rules: a whitelist
signup that asked only for a wallet connection and a signature
on a link matching the official channel (screened safe), and a
"loot vault" offer whose promises and asks failed every check
(discarded as a scam).
