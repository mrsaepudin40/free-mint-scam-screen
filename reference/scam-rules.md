# Scam rules — free-mint / airdrop offer screening

The screener (`scripts/screen.py`) scores one offer snapshot from
the facts the agent supplies. It never fetches the URL, never
checks a contract, and never connects a wallet. Every fact in
the snapshot must come from a source the agent actually read:
the offer page, the project's official channel, or the block
explorer.

## Offer snapshot schema

```json
{
  "offer_name": "MoonPepe Free Mint",
  "url": "https://moonpepe.xyz/claim",
  "source": "community_post",
  "asks": ["connect_wallet", "approve_token"],
  "claims": ["free_mint", "limited_time"],
  "contract_verified": null,
  "official_link_matches": true,
  "domain_age_days": 120,
  "mint_price_native": 0,
  "notes": "free text, what was actually seen"
}
```

### Required fields

- `offer_name` — the offer as named in the post or page, a string.
- `url` — the exact link in the offer, a string.
- `source` — where the offer arrived from. One of:
  `official_channel`, `community_post`, `dm`, `ad`, `unknown`.
- `asks` — what the offer asks the claimer to do, a list.
  Allowed values: `connect_wallet`, `sign_message`,
  `approve_token`, `send_funds`, `pay_mint_fee`, `enter_seed`,
  `enter_private_key`, `kyc_id`, `download_file`, `install_app`.

### Optional fields

- `claims` — what the offer promises, a list. Allowed values:
  `free_mint`, `guaranteed_profit`, `double_your_money`,
  `celebrity_endorsement`, `limited_time`.
- `contract_verified` — `true` when the mint contract is
  verified on the block explorer, `false` when it is not,
  `null` when unknown.
- `official_link_matches` — `true` when the link matches a
  link posted by the project's own official channel, `false`
  when it does not, `null` when it could not be confirmed.
- `domain_age_days` — age of the offer domain in days, a
  number, or `null` when unknown.
- `mint_price_native` — the mint price in the chain's native
  token, `0` when free. Informational only; the `pay_mint_fee`
  ask carries the weight.
- `notes` — free text: what was actually seen, and where.

Refuse a snapshot that is not JSON, or that lacks `offer_name`,
`url`, `source`, or `asks`. Never invent a fact the source did
not return: unknown is `null`, not a guess.

## Hard blockers — automatic DO NOT CONNECT

Any one of these ends the screen in DO NOT CONNECT, whatever
the score:

| ask | reason |
| --- | --- |
| `enter_seed` | No legitimate mint ever needs the seed phrase. |
| `enter_private_key` | No legitimate mint ever needs the private key. |
| `send_funds` | A "free" mint that asks the claimer to send funds first. |
| `download_file` | A mint that asks the claimer to download and run a file. |

## Weighted flags

| flag | weight | reason |
| --- | --- | --- |
| `pay_mint_fee` | +30 | Advertised as free but charges a mint fee. |
| `link_not_official` | +30 | Link does not match the project's official channels. |
| `approve_token` | +25 | Token approval; an unlimited approval can drain the wallet. |
| `kyc_id` | +25 | Government ID for a free mint. |
| `guaranteed_profit` | +25 | No legitimate mint can guarantee profit. |
| `double_your_money` | +25 | Classic advance-fee scam pattern. |
| `domain_age_days < 7` | +25 | Mint sites younger than a week are high risk. |
| `contract_unverified` | +20 | Unverified mint contracts hide what they do. |
| `source: dm` | +20 | Legitimate mints are not offered by DM. |
| `celebrity_endorsement` | +15 | Endorsements in mint posts are usually faked or bought. |
| `domain_age_days < 30` | +15 | Very new domains deserve extra checks. |
| `source: ad` | +15 | Ads are cheap to buy and often impersonate real projects. |
| `source: unknown` | +15 | No traceable source, cannot be verified. |
| `install_app` | +15 | Installs from a mint link are a common drainer vector. |
| `limited_time` | +10 | Countdown pressure is a persuasion tactic, not scarcity. |
| `contract_unknown` | +10 | Verification status unknown; check the explorer first. |
| `link_match_unknown` | +10 | Could not confirm the link against official channels. |
| `sign_message` | +5 | Blind signing can authorise a transfer; read it first. |
| `source: community_post` | +5 | Not from the official channel. |

## Green flags (subtracted)

| flag | weight | reason |
| --- | --- | --- |
| `contract_verified` | −10 | Contract verified on the block explorer. |
| `official_link_matches` | −10 | Link matches the project's official channels. |
| `official_channel_source` | −5 | Offer came from the project's official channel. |

## Verdict bands

The score is clamped to 0–100.

| score | verdict | meaning |
| --- | --- | --- |
| 0–19 | LOOKS SAFE | No red flag in the supplied facts. Not a guarantee. |
| 20–49 | CAUTION | Check further only with a fresh empty wallet. |
| 50–100 | DO NOT CONNECT | Do not connect, sign, send, or download anything. |

Any hard blocker forces DO NOT CONNECT regardless of score.

## Honest limits

- A LOOKS SAFE verdict means no red flag was found in the
  facts supplied. It is not a guarantee the offer is safe:
  a verified contract can still be malicious, and an official
  channel can be hacked.
- The screener judges the facts in the snapshot. Wrong facts
  in give a wrong verdict out. The agent's job is to gather
  the facts fresh: open the link, read what it actually asks,
  compare it with the project's official channel, and check
  the contract on the explorer.
- A CAUTION verdict is not permission to connect the main
  wallet. It is permission to keep checking, with an empty
  wallet, after reading every signature.
