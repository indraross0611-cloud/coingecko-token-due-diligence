# Token Due-Diligence Agent — CoinGecko x Superteam Hackathon

**Track:** AI Agents — *Long Tail: AI Agents with CoinGecko Data* (Superteam Earn)
**Idea A (chosen 8 Dec 2026):** paste a Solana contract address, get a transparent,
auditable risk verdict on the token. Read-only, no wallet, no trading.

> Automated due-diligence signal only — not financial advice.

## What it does

```
$ export COINGECKO_API_KEY=...   # Analyst key, received 9 Dec 2026
$ python agent.py DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263

TOKEN DUE-DILIGENCE  —  Bonk (BONK)
Price $0.00000189 · Market cap $166.22M · 24h volume $16.73M
Change 24h -2.25% · 7d -11.05% · 30d -29.66% · -96.76% from ATH
SCORE: 63/100 → MEDIUM RISK
```

It prints the raw numbers first, then a 0–100 score broken into five
sub-scores, then a verdict (**LOW / MEDIUM / HIGH RISK**) with three
bullet reasons. Every point in the score can be traced back to a printed
raw number — the score is auditable, not a black box.

## How to run

No dependencies — Python 3.10+ standard library only.

```bash
python agent.py <solana_contract_address> [--json]
```

Examples (live-tested 9 Dec 2026 with the Analyst key, outputs in `examples/`):

```bash
python agent.py So11111111111111111111111111111111111111112   # Wrapped SOL
python agent.py DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263   # BONK
python agent.py JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN   # JUP (Jupiter)
```

Exit codes: `0` ok, `2` bad address format, `3` token not found on
CoinGecko, `4` rate-limited after retries, `5` network/API error.

## API key (optional)

```bash
export COINGECKO_API_KEY=your_key_here   # or copy .env.example to .env
```

Without a key the agent uses the free public API (`api.coingecko.com`)
and works fully for price/market data. With the hackathon Analyst key
(received 9 Dec 2026 via the Tally form; Analyst access until
31 Dec 2026) it switches to `pro-api.coingecko.com` and enables the
onchain endpoints. The key is never hardcoded and never committed
(see `.gitignore`); keep it in `.env` only.

## Endpoints used

| Endpoint | Key? | Used for |
|---|---|---|
| `GET /coins/solana/contract/{address}` | No — free public API | Name/symbol, price, market cap, 24h volume, price change 24h/7d/30d, ATH + drawdown, circulating/total supply, tickers (exchange breadth) |
| `GET /onchain/networks/solana/tokens/{address}?include=top_pools` | **Yes** | Pool liquidity/reserve, FDV, 24h volume, buy/sell txns, pool age |
| `GET /onchain/networks/solana/tokens/{address}/info` | **Yes** | GT Score, holder count/distribution, mint/freeze authority, honeypot flag, socials |
| `GET /onchain/networks/solana/tokens/{address}/top_holders` | **Yes** | Top-holder list — verified live 9 Dec 2026 (returns `holders[]` with `percentage` per wallet); the agent reads the top-10 share from `/info` instead, so this endpoint is currently unused |

Verified 8 Dec 2026: **all `/onchain/` endpoints return 401 without a
key**, while `/coins/solana/contract/` works key-free. That is why the
concentration pillar is honestly marked UNVERIFIED in free mode instead
of pretending holder data exists.

Verified 9 Dec 2026 with the key: `/info` returns `gt_score`,
`holders.count` + `holders.distribution_percentage.top_10` (string
percent), `mint_authority` / `freeze_authority` (`"no"` = disabled),
`is_honeypot` (`"unknown"` / `"yes"` / `"no"`) and
`developer_holding_percentage`. The first draft of `agent.py` guessed
different field names (`mint_authority_disabled`, `honeypot`, flat
`top_10_holders_percentage`) — corrected 9 Dec 2026 to the real ones.
`/tokens/{address}` itself carries no holder fields at all.

Other verified quirks:

- The contract endpoint caps tickers at 100 and returns
  `trust_score: null` for every ticker, so the report says trust score
  is "not provided by this endpoint" rather than reporting 0 green.
- `genesis_date` is `null` for SOL/BONK/JUP on this endpoint, so token
  age currently comes from the ATH date, not a launch date. Pool
  creation dates (onchain, key-gated) will fix this.
- Wrapped SOL's CoinGecko market cap (~$830M) is only the wrapped
  portion, not SOL's full market cap — its market-size sub-score is
  understated for that reason.

## Scoring rubric (0–100, higher = safer)

| Pillar | Max | How it is scored |
|---|---|---|
| Liquidity | 25 | 24h volume tiers: ≥$100M 25, ≥$10M 20, ≥$1M 15, ≥$100K 10, ≥$10K 5, else 2 |
| Market size | 20 | Market-cap tiers: ≥$10B 20, ≥$1B 16, ≥$100M 12, ≥$10M 8, ≥$1M 4, else 0 |
| Volatility | 20 | Worst of \|7d\| / \|30d\| move: ≤10% 20, ≤20% 16, ≤35% 12, ≤50% 8, ≤75% 4, else 0; −2 pts if ≥90% below ATH, −4 if ≥95% below ATH |
| Trading activity | 15 | Turnover (24h vol / mcap) 0–10 + exchange breadth (ticker count) 0–5 |
| Concentration / red flags | 20 | **With key:** GT Score + top-10 holder share + mint/freeze/honeypot flags. **Without key:** neutral 10 + circulating-float bonus (up to +5) − flags (thin volume, ≥95% ATH drawdown) |
| **Verdict** | | **≥70 LOW RISK · 40–69 MEDIUM RISK · <40 HIGH RISK** |

## Sample results (live, 9 Dec 2026 ~07:21 WIB, WITH Analyst key)

| Token | Price | MCap | 24h Vol | 7d / 30d | Score | Verdict |
|---|---|---|---|---|---|---|
| Wrapped SOL | $59.89 | $830M | $277M | −17% / −31% | 69 | MEDIUM RISK |
| BONK | $0.00000189 | $166M | $17M | −11% / −30% | 63 | MEDIUM RISK |
| JUP | $0.199 | $661M | $34M | −17% / −14% | 62 | MEDIUM RISK |

Full outputs: `examples/wrapped-sol.txt`, `examples/bonk.txt`,
`examples/jup.txt`, `examples/bonk.json`, `examples/error-cases.txt`.

The key changed the story: without it all three scored higher because
the concentration pillar was a neutral guess (Wrapped SOL 79 LOW,
BONK 65, JUP 70 LOW in the 9 Dec no-key rehearsal). With verified
holder data, all three land MEDIUM — JUP's top-10 holders own 64.7%
of supply, BONK's 40.7%. The key didn't make tokens look better; it
made the scores honest. BONK's −97% drawdown from ATH is flagged
explicitly.

## Demo script outline (3-minute video)

1. **0:00–0:20 — Problem:** anyone can paste a Solana contract into a
   chat and get rugged; checking liquidity, holders and volatility by
   hand takes 10 minutes across 3 sites.
2. **0:20–1:00 — Live run 1 (BONK):** `python agent.py <BONK address>`
   in the terminal; walk through the raw numbers, the five sub-scores,
   the MEDIUM RISK verdict and the three reasons.
3. **1:00–1:40 — Live run 2 (unknown/rug-like token or bad address):**
   show the graceful error path (bad address → clear message; unknown
   token → "not found" with what to check). Optionally a low-cap token
   scoring HIGH RISK.
4. **1:40–2:30 — How it works:** one diagram — contract address →
   CoinGecko API (free endpoint + key-gated onchain) → transparent
   rubric → verdict. Stress: every score point traces to a printed
   number; holder pillar is labelled UNVERIFIED without the key.
5. **2:30–3:00 — What the key verified + close:** with the Analyst key,
   real holder concentration (top-10 share), GT Score and mint/freeze
   flags feed the same rubric — JUP's 64.7% top-10 share is why it
   lands MEDIUM. Repo link + "Data by CoinGecko API".

## Architecture

`architecture.svg` — address → CoinGecko API (free endpoint + key-gated
onchain) → transparent rubric → verdict. Plain SVG, no generated imagery.

## Files

- `agent.py` — the whole agent (stdlib only)
- `architecture.svg` — the diagram above
- `examples/` — live sample outputs
- `demo/` — 3-minute demo script, runner and rehearsal log
- `.env.example`, `.gitignore` — key handling
- `LICENSE` (MIT), `PLAN.md` — what remains before submission

Data by CoinGecko API.
