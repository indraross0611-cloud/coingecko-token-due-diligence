#!/usr/bin/env python3
"""
Token due-diligence agent — CoinGecko x Superteam hackathon (Idea A).
Long Tail: AI Agents with CoinGecko Data.

Usage:
    python agent.py <solana_contract_address> [--json]

Read-only, no wallet, no trading. Uses only the Python standard library.

Data sources (all CoinGecko API v3):
  * FREE, no key:  GET /coins/solana/contract/{address}
      -> name/symbol, price, market cap, 24h volume, price change
         24h / 7d / 30d, ATH + drawdown, circulating/total supply,
         tickers (exchanges + trust scores).
  * KEY-ONLY:      GET /onchain/networks/solana/tokens/{address}?include=top_pools
                   GET /onchain/networks/solana/tokens/{address}/info
                   GET /onchain/networks/solana/tokens/{address}/top_holders
      -> pool liquidity/reserve, GT Score, holder count + distribution,
         mint/freeze authority, honeypot flag.
      These return 401 without a key (verified 8 Dec 2026). They are
      attempted ONLY when COINGECKO_API_KEY is set; otherwise the agent
      scores the concentration pillar as "unverified" (neutral) and says so.

Env:
    COINGECKO_API_KEY   optional Analyst/Pro key from the hackathon Tally
                        form. Never hardcode it. When set, requests go to
                        pro-api.coingecko.com with the x-cg-pro-api-key
                        header and the onchain endpoints are enabled.

Exit codes: 0 ok, 2 bad address format, 3 token not found, 4 rate-limited
after retries, 5 network/API error.
"""

import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

VERSION = "0.1.0"
PUBLIC_BASE = "https://api.coingecko.com/api/v3"
PRO_BASE = "https://pro-api.coingecko.com/api/v3"
USER_AGENT = f"coingecko-due-diligence-agent/{VERSION} (hackathon prototype)"

BASE58 = re.compile(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$")

# ---------------------------------------------------------------- errors


class AgentError(Exception):
    def __init__(self, message, code):
        super().__init__(message)
        self.code = code


# ---------------------------------------------------------------- fetching


def _base_and_headers():
    """Public host without a key; Pro host + header when the key is set."""
    key = os.environ.get("COINGECKO_API_KEY", "").strip()
    if key:
        return PRO_BASE, {"x-cg-pro-api-key": key}
    return PUBLIC_BASE, {}


def cg_get(path, params=None, retries=3):
    """GET one CoinGecko endpoint. Retries 429s with backoff; 404 -> None."""
    base, extra_headers = _base_and_headers()
    url = base + path
    if params:
        from urllib.parse import urlencode

        url += "?" + urlencode(params)
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    headers.update(extra_headers)
    last_status = None
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                return json.loads(resp.read() or b"{}")
        except urllib.error.HTTPError as e:
            last_status = e.code
            body = (e.read() or b"{}").decode("utf-8", "replace")
            if e.code == 404:
                return None
            if e.code == 401:
                raise AgentError(
                    "CoinGecko returned 401 (unauthorised). "
                    "This endpoint needs an API key — set COINGECKO_API_KEY.",
                    5,
                )
            if e.code == 429 and attempt < retries:
                wait = [2, 6, 15][attempt]
                print(
                    f"  [rate-limited by CoinGecko, waiting {wait}s and retrying...]",
                    file=sys.stderr,
                )
                time.sleep(wait)
                continue
            raise AgentError(
                f"CoinGecko API error {e.code}: {body[:200]}", 5
            )
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            if attempt < retries:
                time.sleep(2 * (attempt + 1))
                continue
            raise AgentError(f"Network error reaching CoinGecko: {e}", 5)
    raise AgentError(
        f"CoinGecko rate-limited us (429) after {retries} retries. "
        "Free tier is ~30 calls/min — wait a minute and try again.",
        4,
    )


def validate_address(address):
    if not BASE58.match(address or ""):
        raise AgentError(
            f"'{address}' is not a valid Solana contract address "
            "(expected 32-44 base58 characters, e.g. "
            "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263).",
            2,
        )
    return address


# ---------------------------------------------------------------- scoring
# Each sub-score is computed from raw numbers only, so the final score is
# fully auditable from the printed report. Rubric is in README.md.


def _tier(value, tiers):
    """tiers: list of (threshold, points) descending. Returns points."""
    if value is None:
        return 0
    for threshold, points in tiers:
        if value >= threshold:
            return points
    return 0


def score_liquidity(vol24):
    # 0-25, from absolute 24h volume.
    return _tier(
        vol24,
        [(100_000_000, 25), (10_000_000, 20), (1_000_000, 15),
         (100_000, 10), (10_000, 5), (0, 2)],
    )


def score_market_size(mcap):
    # 0-20, from market cap.
    return _tier(
        mcap,
        [(10_000_000_000, 20), (1_000_000_000, 16), (100_000_000, 12),
         (10_000_000, 8), (1_000_000, 4), (0, 0)],
    )


def score_volatility(chg7d, chg30d, ath_drawdown_pct):
    # 0-20. Uses the larger of |7d| and |30d| moves; deep ATH drawdown
    # costs up to 4 extra points (a token 95%+ off ATH is a warning sign).
    moves = [abs(x) for x in (chg7d, chg30d) if x is not None]
    worst = max(moves) if moves else None
    if worst is None:
        pts = 10  # no move data: neutral, not a pass
    else:
        pts = _tier(
            worst,
            [(75, 0), (50, 4), (35, 8), (20, 12), (10, 16), (0, 20)],
        )
    if ath_drawdown_pct is not None and ath_drawdown_pct <= -95:
        pts = max(0, pts - 4)
    elif ath_drawdown_pct is not None and ath_drawdown_pct <= -90:
        pts = max(0, pts - 2)
    return pts


def score_activity(vol24, mcap, n_tickers):
    # 0-15: turnover (volume / market cap) 0-10 + exchange breadth 0-5.
    turnover = (vol24 / mcap) if (vol24 and mcap) else None
    t_pts = _tier(
        turnover,
        [(0.20, 10), (0.10, 8), (0.05, 6), (0.02, 4), (0.005, 2), (0, 0)],
    ) if turnover is not None else 0
    b_pts = _tier(
        n_tickers,
        [(30, 5), (10, 3), (3, 1), (0, 0)],
    ) if n_tickers is not None else 0
    return t_pts + b_pts


def score_concentration(onchain, circ, total, vol24, ath_drawdown_pct):
    """0-20. With the Analyst key this uses real holder data; without it
    the pillar is explicitly UNVERIFIED (neutral 10) plus float/flag checks.
    Returns (points, verified_bool, notes_list)."""
    notes = []
    if onchain:
        # Field names verified live 9 Dec 2026 against the hackathon
        # Analyst key, /onchain/.../tokens/{address}/info. The /tokens
        # endpoint carries NO holder fields at all. Any signal we cannot
        # find is reported, not invented.
        attrs = (onchain.get("data") or {}).get("attributes") or {}
        gt = attrs.get("gt_score")
        holders = attrs.get("holders") or {}
        # holders: {"count": int, "distribution_percentage":
        #           {"top_10": "40.74", "11_20": ..., "21_40": ...,
        #            "rest": ...}, "last_updated": ...}
        top10 = None
        if isinstance(holders, dict):
            dist = holders.get("distribution_percentage") or {}
            raw = dist.get("top_10")
            if raw is not None:
                try:
                    top10 = float(raw)
                except (TypeError, ValueError):
                    top10 = None
        if top10 is None:  # fallback: flat field names, if added later
            for key in ("top_10_holders_percentage", "top10_percentage",
                        "top_holders_percentage"):
                if attrs.get(key) is not None:
                    try:
                        top10 = float(attrs[key])
                    except (TypeError, ValueError):
                        top10 = None
                    break
        holder_count = (holders.get("count")
                        if isinstance(holders, dict) else None)
        pts = 10
        if gt is not None:
            pts = max(0, min(20, int(round(float(gt) / 5))))  # GT is 0-100
            notes.append(f"GeckoTerminal GT Score {float(gt):.1f}/100")
        if top10 is not None:
            pts = _tier(100 - top10, [(90, 20), (70, 15), (50, 10), (30, 5), (0, 0)])
            notes.append(f"top-10 holders own {top10:.1f}% of supply")
        if holder_count:
            notes.append(f"{holder_count:,} holders")
        # mint/freeze authority: "no" = disabled (good), "yes" = enabled.
        for field, label in (("mint_authority", "mint authority"),
                             ("freeze_authority", "freeze authority")):
            val = attrs.get(field)
            if val is False or (isinstance(val, str)
                                and val.lower() == "yes"):
                notes.append(f"WARNING: {label} is NOT disabled")
                pts = max(0, pts - 5)
        honeypot = attrs.get("is_honeypot", attrs.get("honeypot"))
        if honeypot is True or (isinstance(honeypot, str)
                                and honeypot.lower() == "yes"):
            notes.append("WARNING: flagged as a honeypot")
            pts = 0
        elif isinstance(honeypot, str) and honeypot.lower() == "unknown":
            notes.append("honeypot status unknown")
        dev_hold = attrs.get("developer_holding_percentage")
        try:
            dev_hold_f = float(dev_hold) if dev_hold is not None else None
        except (TypeError, ValueError):
            dev_hold_f = None
        if dev_hold_f:
            notes.append(f"developer holds {dev_hold_f:.1f}% of supply")
        return pts, True, notes or ["onchain data present, no holder breakdown found"]
    # No-key path: neutral base + float + red-flag checks.
    pts = 10
    notes.append("UNVERIFIED — holder data needs the CoinGecko Analyst key "
                 "(onchain endpoints return 401 without it)")
    if circ is not None and total:
        float_pct = circ / total * 100
        pts += _tier(float_pct, [(80, 5), (50, 3), (20, 1), (0, 0)])
        notes.append(f"circulating float {float_pct:.1f}% of total supply")
        if float_pct < 20:
            notes.append("WARNING: low circulating float — most supply "
                         "is locked/insider-held")
    if vol24 is not None and vol24 < 10_000:
        pts = max(0, pts - 5)
        notes.append("WARNING: 24h volume under $10k — thin market")
    if ath_drawdown_pct is not None and ath_drawdown_pct <= -95:
        pts = max(0, pts - 3)
        notes.append(f"WARNING: {ath_drawdown_pct:.0f}% below all-time high")
    return max(0, min(20, pts)), False, notes


def build_report(address, coin, onchain_token, onchain_info):
    md = (coin or {}).get("market_data") or {}
    price = (md.get("current_price") or {}).get("usd")
    mcap = (md.get("market_cap") or {}).get("usd")
    vol24 = (md.get("total_volume") or {}).get("usd")
    chg24 = md.get("price_change_percentage_24h")
    chg7d = (md.get("price_change_percentage_7d_in_currency") or {}).get("usd")
    chg30d = (md.get("price_change_percentage_30d_in_currency") or {}).get("usd")
    ath = (md.get("ath") or {}).get("usd")
    ath_chg = (md.get("ath_change_percentage") or {}).get("usd")
    ath_date = (md.get("ath_date") or {}).get("usd")
    circ = md.get("circulating_supply")
    total = md.get("total_supply")
    tickers = coin.get("tickers") or []
    # NOTE: the contract endpoint returns trust_score=null for every
    # ticker (verified 8 Dec 2026), so a "green" count would be a lie.
    # Report the count only when the field is actually populated.
    trust_scores = [t.get("trust_score") for t in tickers
                    if t.get("trust_score") is not None]
    trusted = [t for t in tickers if t.get("trust_score") == "green"]
    n_trusted = len(trusted) if trust_scores else None
    n_tickers = len(tickers)

    sub = {
        "liquidity": score_liquidity(vol24),
        "market_size": score_market_size(mcap),
        "volatility": score_volatility(chg7d, chg30d, ath_chg),
        "activity": score_activity(vol24, mcap, n_tickers),
    }
    conc_pts, conc_verified, conc_notes = score_concentration(
        onchain_info or onchain_token, circ, total, vol24, ath_chg
    )
    sub["concentration"] = conc_pts
    total_score = sum(sub.values())

    if total_score >= 70:
        verdict = "LOW RISK"
    elif total_score >= 40:
        verdict = "MEDIUM RISK"
    else:
        verdict = "HIGH RISK"

    # Three reasons: weakest pillars first, then the sharpest raw fact.
    pillar_names = {
        "liquidity": "liquidity",
        "market_size": "market size",
        "volatility": "volatility",
        "activity": "trading activity",
        "concentration": "holder concentration",
    }
    pillar_max = {"liquidity": 25, "market_size": 20, "volatility": 20,
                  "activity": 15, "concentration": 20}
    weakest = sorted(sub, key=lambda k: sub[k] / pillar_max[k])[:2]
    reasons = []
    for k in weakest:
        reasons.append(
            f"Weakest pillar: {pillar_names[k]} "
            f"({sub[k]}/{pillar_max[k]} points)."
        )
    if not conc_verified:
        reasons.append(
            "Holder concentration is UNVERIFIED (no API key) — "
            "do not treat this as a clean bill of health."
        )
    elif conc_notes:
        reasons.append(conc_notes[0])
    if ath_chg is not None and ath_chg <= -90:
        reasons.append(f"Price is {ath_chg:.0f}% below its all-time high "
                        f"(${ath:,.4g} on {ath_date or 'n/a'}).")
    reasons = reasons[:3]

    return {
        "address": address,
        "name": coin.get("name"),
        "symbol": (coin.get("symbol") or "").upper(),
        "coingecko_id": coin.get("id"),
        "price_usd": price,
        "market_cap_usd": mcap,
        "volume_24h_usd": vol24,
        "price_change_24h_pct": chg24,
        "price_change_7d_pct": chg7d,
        "price_change_30d_pct": chg30d,
        "ath_usd": ath,
        "ath_change_pct": ath_chg,
        "ath_date": ath_date,
        "circulating_supply": circ,
        "total_supply": total,
        "tickers_count": n_tickers,
        "trusted_tickers_count": n_trusted,
        "genesis_date": coin.get("genesis_date"),
        "onchain_verified": conc_verified,
        "concentration_notes": conc_notes,
        "sub_scores": sub,
        "score": total_score,
        "verdict": verdict,
        "reasons": reasons,
    }


# ---------------------------------------------------------------- output


def fmt_usd(v):
    if v is None:
        return "n/a"
    if v == 0:
        return "$0"
    if v < 0.0001:
        return f"${v:.2e}"
    if v < 1:
        return f"${v:.6f}".rstrip("0").rstrip(".")
    if v >= 1_000_000_000:
        return f"${v / 1e9:,.2f}B"
    if v >= 1_000_000:
        return f"${v / 1e6:,.2f}M"
    if v >= 1_000:
        return f"${v / 1e3:,.1f}K"
    return f"${v:,.2f}"


def fmt_pct(v):
    return f"{v:+.2f}%" if v is not None else "n/a"


def print_report(r, key_mode):
    print("=" * 64)
    print(f"TOKEN DUE-DILIGENCE  —  {r['name']} ({r['symbol']})")
    print("=" * 64)
    print(f"Contract : {r['address']}")
    print(f"CoinGecko: {r['coingecko_id']}  |  data mode: {key_mode}")
    print()
    print("RAW NUMBERS (CoinGecko API v3, live)")
    print(f"  Price          : ${r['price_usd']:,.6g}" if r["price_usd"] is not None else "  Price          : n/a")
    print(f"  Market cap     : {fmt_usd(r['market_cap_usd'])}")
    print(f"  24h volume     : {fmt_usd(r['volume_24h_usd'])}")
    print(f"  Change 24h     : {fmt_pct(r['price_change_24h_pct'])}")
    print(f"  Change 7d      : {fmt_pct(r['price_change_7d_pct'])}")
    print(f"  Change 30d     : {fmt_pct(r['price_change_30d_pct'])}")
    print(f"  ATH            : {fmt_usd(r['ath_usd'])} "
          f"({fmt_pct(r['ath_change_pct'])} from ATH, {r['ath_date'] or 'n/a'})")
    print(f"  Circulating    : {r['circulating_supply']:,.0f}" if r["circulating_supply"] else "  Circulating    : n/a")
    print(f"  Total supply   : {r['total_supply']:,.0f}" if r["total_supply"] else "  Total supply   : n/a")
    tickers_line = f"  Tickers        : {r['tickers_count']} exchanges listed"
    if r["trusted_tickers_count"] is not None:
        tickers_line += (f", {r['trusted_tickers_count']} with green "
                         "trust score")
    else:
        tickers_line += " (trust score not provided by this endpoint)"
    print(tickers_line)
    print()
    print("SCORE (0-100, higher = safer)")
    for k, label, mx in [("liquidity", "Liquidity", 25),
                         ("market_size", "Market size", 20),
                         ("volatility", "Volatility", 20),
                         ("activity", "Trading activity", 15),
                         ("concentration", "Concentration / red flags", 20)]:
        print(f"  {label:<28} {r['sub_scores'][k]:>2}/{mx}")
    print(f"  {'TOTAL':<28} {r['score']:>2}/100")
    print()
    print(f"VERDICT: {r['verdict']}  ({r['score']}/100)")
    print("Why:")
    for reason in r["reasons"]:
        print(f"  - {reason}")
    for note in r["concentration_notes"]:
        if note.startswith("WARNING"):
            print(f"  ! {note}")
    print()
    print("Disclaimer: automated due-diligence signal only, not financial "
          "advice. Always verify the contract address yourself.")
    print("Data by CoinGecko API.")


# ---------------------------------------------------------------- main


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__.strip().split("\n\n")[0])
        print("Usage: python agent.py <solana_contract_address> [--json]")
        print("Example: python agent.py "
              "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263")
        return 0
    address = validate_address(argv[1])
    want_json = "--json" in argv[2:]

    key = os.environ.get("COINGECKO_API_KEY", "").strip()
    key_mode = "Pro/Analyst key (onchain enabled)" if key else \
        "free public API (onchain holder data unavailable)"

    coin = cg_get(
        f"/coins/solana/contract/{address}",
        {"localization": "false", "tickers": "true", "market_data": "true",
         "community_data": "false", "developer_data": "false"},
    )
    if coin is None:
        raise AgentError(
            f"Token not found: CoinGecko has no listing for Solana contract "
            f"{address}. Check the address — a wrong character, a token on "
            "another chain, or a token too new/unlisted for CoinGecko.",
            3,
        )

    # Onchain endpoints: key-gated (401 without a key). Attempt only with key.
    onchain_token = onchain_info = None
    if key:
        time.sleep(0.5)
        try:
            onchain_token = cg_get(
                f"/onchain/networks/solana/tokens/{address}",
                {"include": "top_pools"},
            )
        except AgentError as e:
            print(f"  [onchain token data unavailable: {e}]", file=sys.stderr)
        time.sleep(0.5)
        try:
            onchain_info = cg_get(
                f"/onchain/networks/solana/tokens/{address}/info"
            )
        except AgentError as e:
            print(f"  [onchain info unavailable: {e}]", file=sys.stderr)

    report = build_report(address, coin, onchain_token, onchain_info)
    if want_json:
        print(json.dumps(report, indent=2))
    else:
        print_report(report, key_mode)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except AgentError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(e.code)
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        sys.exit(130)
