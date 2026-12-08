# Token Due-Diligence Agent — CoinGecko x Superteam Hackathon

**Track:** AI Agents — *Long Tail: AI Agents with CoinGecko Data* (Superteam Earn)
**Idea A (chosen 8 Dec 2026):** paste a Solana contract address, get a transparent,
auditable risk verdict on the token. Read-only, no wallet, no trading.

> Automated due-diligence signal only — not financial advice.

## What it does

```
$ python agent.py DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263

TOKEN DUE-DILIGENCE  —  Bonk (BONK)
Price $0.00000192 · Market cap $169.20M · 24h volume $17.09M
Change 24h +0.24% · 7d -11.44% · 30d -30.80% · -96.70% from ATH
SCORE: 65/100 → MEDIUM RISK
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

Examples (live-tested 8 Dec 2026, outputs in `examples/`):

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
(requested via the Tally form, pending) it switches to
`pro-api.coingecko.com` and enables the onchain endpoints. The key is
never hardcoded and never committed (see `.gitignore`).

## Endpoints used

| Endpoint | Key? | Used for |
|---|---|---|
| `GET /coins/solana/contract/{address}` | No — free public API | Name/symbol, price, market cap, 24h volume, price change 24h/7d/30d, ATH + drawdown, circulating/total supply, tickers (exchange breadth) |
| `GET /onchain/networks/solana/tokens/{address}?include=top_pools` | **Yes** | Pool liquidity/reserve, FDV, 24h volume, buy/sell txns, pool age |
| `GET /onchain/networks/solana/tokens/{address}/info` | **Yes** | GT Score, holder count/distribution, mint/freeze authority, honeypot flag, socials |
| `GET /onchain/networks/solana/tokens/{address}/top_holders` | **Yes** | Top-holder list (planned — see PLAN.md) |

Verified 8 Dec 2026: **all `/onchain/` endpoints return 401 without a
key**, while `/coins/solana/contract/` works key-free. That is why the
concentration pillar is honestly marked UNVERIFIED in free mode instead
of pretending holder data exists.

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

## Sample results (live, 8 Dec 2026 ~21:40 WIB)

| Token | Price | MCap | 24h Vol | 7d / 30d | Score | Verdict |
|---|---|---|---|---|---|---|
| Wrapped SOL | $59.89 | $830M | $294M | −18% / −33% | 79 | LOW RISK |
| BONK | $0.00000192 | $169M | $17M | −11% / −31% | 65 | MEDIUM RISK |
| JUP | $0.199 | $661M | $37M | −19% / −17% | 68 | MEDIUM RISK |

Full outputs: `examples/wrapped-sol.txt`, `examples/bonk.txt`,
`examples/jup.txt`, `examples/bonk.json`, `examples/error-cases.txt`.

Note the market was sharply down that day (SOL −33% in 30d), which is
why even large caps land in MEDIUM — the volatility pillar is doing
its job. BONK's −97% drawdown from ATH is flagged explicitly.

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
5. **2:30–3:00 — What the key unlocks + close:** with the Analyst key,
   real holder concentration, pool liquidity and GT Score feed the same
   rubric. Repo link + "Data by CoinGecko API".

## Files

- `agent.py` — the whole agent (stdlib only)
- `examples/` — live sample outputs
- `.env.example`, `.gitignore` — key handling
- `PLAN.md` — what remains before submission

Data by CoinGecko API.
