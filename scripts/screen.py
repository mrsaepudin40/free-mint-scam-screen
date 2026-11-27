#!/usr/bin/env python3
"""Screen a free-mint / airdrop offer for scam red flags.

Reads one offer snapshot (JSON, see reference/scam-rules.md) and
writes a screen report with a risk score (0-100) and a verdict:
LOOKS SAFE, CAUTION, or DO NOT CONNECT.

Standard library only. No network calls, no API key, nothing to
install. All judgement comes from the facts in the input file;
the screener never fetches the URL or checks the contract
itself -- the agent supplies those facts.

Usage:
    python3 scripts/screen.py --input offer.json --output screen.json
"""

import argparse
import json
import sys

# --- Hard blockers: any one of these ends the screen in DO NOT CONNECT.
HARD_BLOCKERS = {
    "enter_seed": "Asks for the seed phrase. No legitimate mint ever needs it.",
    "enter_private_key": "Asks for the private key. No legitimate mint ever needs it.",
    "send_funds": "Asks the claimer to send funds to receive a 'free' mint.",
    "download_file": "Asks the claimer to download and run a file to claim.",
}

# --- Weighted flags: (weight, reason)
ASK_FLAGS = {
    "approve_token": (
        25,
        "Asks for a token approval. An unlimited approval can drain the wallet.",
    ),
    "pay_mint_fee": (
        30,
        "Charges a mint fee while advertised as free. A free mint that costs money is not free.",
    ),
    "kyc_id": (
        25,
        "Asks for a government ID for a free mint. Identity documents are never needed to mint.",
    ),
    "install_app": (
        15,
        "Asks the claimer to install an app to claim. Installs from a mint link are a common drainer vector.",
    ),
    "sign_message": (
        5,
        "Asks for a wallet signature. Blind signing can authorise a transfer; read the message before signing.",
    ),
    "connect_wallet": (
        0,
        "Asks to connect a wallet. Normal for a mint, on its own not a flag.",
    ),
}

CLAIM_FLAGS = {
    "guaranteed_profit": (
        25,
        "Promises guaranteed profit. No legitimate mint can guarantee profit.",
    ),
    "double_your_money": (
        25,
        "Promises to double money sent. A classic advance-fee scam pattern.",
    ),
    "celebrity_endorsement": (
        15,
        "Uses a celebrity endorsement. Endorsements in mint posts are usually faked or bought.",
    ),
    "limited_time": (
        10,
        "Uses countdown / urgency pressure. Pressure is a persuasion tactic, not proof of scarcity.",
    ),
    "free_mint": (
        0,
        "Advertised as a free mint. On its own not a flag.",
    ),
}

SOURCE_FLAGS = {
    "official_channel": (0, "Came from the project's official channel."),
    "community_post": (5, "Came from a community post, not the official channel."),
    "dm": (20, "Arrived by direct message. Legitimate mints are not offered by DM."),
    "ad": (15, "Arrived as a paid ad. Ads are cheap to buy and often impersonate real projects."),
    "unknown": (15, "Source unknown. An offer with no traceable source cannot be verified."),
}

# --- Green flags: (weight, reason) -- subtracted from the score.
GREEN_FLAGS = {
    "contract_verified": (
        -10,
        "Contract is verified on the block explorer.",
    ),
    "official_link_matches": (
        -10,
        "Link matches the project's official channels.",
    ),
    "official_channel_source": (
        -5,
        "Offer came from the project's official channel.",
    ),
}

VERDICT_BANDS = (
    (50, "DO NOT CONNECT"),
    (20, "CAUTION"),
    (0, "LOOKS SAFE"),
)

RECOMMENDATIONS = {
    "DO NOT CONNECT": (
        "Do not connect a wallet, do not sign anything, do not send "
        "funds, and do not download anything from this offer. Report "
        "and block the source."
    ),
    "CAUTION": (
        "Do not connect the main wallet. If the offer is checked "
        "further, use a fresh empty wallet, read every signature "
        "before signing, never approve an unlimited spend, and verify "
        "the contract and the official link first."
    ),
    "LOOKS SAFE": (
        "No red flag found in the supplied facts, but that is not a "
        "guarantee. Verify the contract on the explorer, confirm the "
        "link on the project's official channel, and still use a "
        "fresh wallet for the first interaction."
    ),
}


def fail(message):
    print(f"screen.py: error: {message}", file=sys.stderr)
    sys.exit(2)


def load_offer(path):
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except FileNotFoundError:
        fail(f"input file not found: {path}")
    except json.JSONDecodeError as exc:
        fail(f"input is not valid JSON: {exc}")
    if not isinstance(data, dict):
        fail("input must be a JSON object")
    for field in ("offer_name", "url", "source", "asks"):
        if field not in data:
            fail(f"missing required field: {field}")
    if not isinstance(data["asks"], list):
        fail("field 'asks' must be a list")
    if data["source"] not in SOURCE_FLAGS:
        fail(f"unknown source: {data['source']!r}")
    return data


def screen(offer):
    flags = []
    green = []
    hard_blockers = []
    score = 0

    asks = set(offer["asks"])
    claims = set(offer.get("claims", []))

    # Hard blockers.
    for ask, reason in HARD_BLOCKERS.items():
        if ask in asks:
            hard_blockers.append({"flag": ask, "reason": reason})

    # Weighted ask flags.
    for ask, (weight, reason) in ASK_FLAGS.items():
        if ask in asks and weight:
            flags.append({"flag": ask, "weight": weight, "reason": reason})
            score += weight

    # Weighted claim flags.
    for claim, (weight, reason) in CLAIM_FLAGS.items():
        if claim in claims and weight:
            flags.append({"flag": claim, "weight": weight, "reason": reason})
            score += weight

    # Source flag.
    weight, reason = SOURCE_FLAGS[offer["source"]]
    if weight:
        flags.append({"flag": f"source:{offer['source']}", "weight": weight, "reason": reason})
        score += weight

    # Contract verification.
    verified = offer.get("contract_verified")
    if verified is False:
        flags.append(
            {
                "flag": "contract_unverified",
                "weight": 20,
                "reason": "Contract is not verified on the block explorer. Unverified mint contracts hide what they do.",
            }
        )
        score += 20
    elif verified is None:
        flags.append(
            {
                "flag": "contract_unknown",
                "weight": 10,
                "reason": "Contract verification status unknown. Check it on the explorer before connecting.",
            }
        )
        score += 10
    else:
        weight, reason = GREEN_FLAGS["contract_verified"]
        green.append({"flag": "contract_verified", "weight": weight, "reason": reason})
        score += weight

    # Official-link match.
    matches = offer.get("official_link_matches")
    if matches is False:
        flags.append(
            {
                "flag": "link_not_official",
                "weight": 30,
                "reason": "Link does not match the project's official channels. Impersonator links are the most common mint scam.",
            }
        )
        score += 30
    elif matches is None:
        flags.append(
            {
                "flag": "link_match_unknown",
                "weight": 10,
                "reason": "Could not confirm the link against the project's official channels.",
            }
        )
        score += 10
    else:
        weight, reason = GREEN_FLAGS["official_link_matches"]
        green.append({"flag": "official_link_matches", "weight": weight, "reason": reason})
        score += weight

    # Domain age.
    age = offer.get("domain_age_days")
    if isinstance(age, (int, float)):
        if age < 7:
            flags.append(
                {
                    "flag": "domain_age_days<7",
                    "weight": 25,
                    "reason": f"Domain is {age} days old. Mint sites younger than a week are high risk.",
                }
            )
            score += 25
        elif age < 30:
            flags.append(
                {
                    "flag": "domain_age_days<30",
                    "weight": 15,
                    "reason": f"Domain is {age} days old. Very new domains deserve extra checks.",
                }
            )
            score += 15

    # Official-channel source is a green flag.
    if offer["source"] == "official_channel":
        weight, reason = GREEN_FLAGS["official_channel_source"]
        green.append({"flag": "official_channel_source", "weight": weight, "reason": reason})
        score += weight

    score = max(0, min(100, score))

    if hard_blockers:
        verdict = "DO NOT CONNECT"
    else:
        verdict = next(v for threshold, v in VERDICT_BANDS if score >= threshold)

    return {
        "offer_name": offer["offer_name"],
        "url": offer["url"],
        "source": offer["source"],
        "score": score,
        "verdict": verdict,
        "hard_blockers": hard_blockers,
        "flags": flags,
        "green_flags": green,
        "recommendation": RECOMMENDATIONS[verdict],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Screen a free-mint / airdrop offer for scam red flags.")
    parser.add_argument("--input", required=True, help="Offer snapshot JSON file.")
    parser.add_argument("--output", required=True, help="Where to write the screen report JSON.")
    args = parser.parse_args(argv)

    offer = load_offer(args.input)
    report = screen(offer)

    with open(args.output, "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")

    print(f"offer: {report['offer_name']}")
    print(f"score: {report['score']}/100")
    print(f"verdict: {report['verdict']}")
    if report["hard_blockers"]:
        for blocker in report["hard_blockers"]:
            print(f"  HARD BLOCKER: {blocker['flag']} — {blocker['reason']}")
    for flag in report["flags"]:
        print(f"  +{flag['weight']} {flag['flag']} — {flag['reason']}")
    for flag in report["green_flags"]:
        print(f"  {flag['weight']} {flag['flag']} — {flag['reason']}")
    print(f"recommendation: {report['recommendation']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
