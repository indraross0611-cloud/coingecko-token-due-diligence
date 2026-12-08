# Demo Video Script — Token Due-Diligence Agent (3 minutes max)

**Hackathon:** CoinGecko x Superteam — Long Tail: AI Agents with CoinGecko Data
**Entry:** Idea A — paste a Solana contract address, get a transparent 0–100 risk score.
**Repo:** https://github.com/indraross0611-cloud/coingecko-token-due-diligence
**Runner:** `./demo.sh` (runs the agent live on BONK, then JUP)
**Rehearsal run:** 9 Dec 2026 — BONK 65/100 MEDIUM RISK, JUP 70/100 LOW RISK
(full log: `demo-run-2026-12-09.txt`)

## How to use this file

- Narration is in blockquotes (`>`). **Read only the blockquotes aloud, word for word.**
- `[ON SCREEN]` lines are stage directions, not spoken.
- **Numbers in the narration are rehearsal values from 9 Dec.** Scores are live
  and can move between rehearsal and recording (JUP was 68 MEDIUM on 8 Dec and
  70 LOW on 9 Dec). Before recording, run `./demo.sh` once and, if a score or
  verdict differs, say the number on the screen, not the number in this file.
- Total narration: **319 words ≈ 2:07–2:27 read aloud** (130–150 wpm;
  2:39 even at a slow 120 wpm), leaving room inside 3:00 for terminal output
  and pauses. Counted mechanically from the blockquote lines. Do not rush;
  do not ad-lib extra claims.

## Recording setup

- Terminal: large font (min 18pt), dark background, window maximised.
  Close unrelated tabs/apps. The terminal is the whole video — no facecam needed.
- Run `bash demo.sh` from `demo/` (or `./demo.sh` after `chmod +x demo.sh` — the executable bit does not survive a GitHub upload) and record the terminal while it runs.
  The script already pauses between runs so the verdict stays readable.
- Record the voiceover separately (or live) and cut to ≤ 3:00.

---

## 0:00–0:20 — The problem

[ON SCREEN: terminal, empty prompt. No code yet — just the narrator.]

> Anyone can paste a Solana contract address into a chat and tell you to buy it. Checking that token properly means opening three different sites — price here, liquidity there, holders somewhere else — and ten minutes later, you still don't know if it's safe. Most people don't check. That's how people get rugged.

## 0:20–1:00 — What the agent does

[ON SCREEN: type `ls` or show the repo folder briefly, then the terminal prompt.]

> So I built a token due-diligence agent. You give it one thing — a Solana contract address — and it checks the token against live CoinGecko data, then gives you a single transparent score out of a hundred, plus a verdict: low, medium, or high risk. It's read-only. No wallet, no trading, nothing to sign. And every point in the score traces back to a number printed on screen, so you can audit it yourself. If it can't verify something, it says so. It doesn't guess. Watch it run.

## 1:00–2:20 — Live run: BONK, then JUP

[ON SCREEN: run `./demo.sh`. Say nothing while each command's output prints;
narrate only in the gaps. The script pauses 5 seconds between runs.]

> First, BONK. I paste the contract address and run it. Price, market cap, twenty-four-hour volume — all live from CoinGecko. The score comes back sixty-five out of a hundred — medium risk. Volatility is the weakest pillar, and BONK is ninety-seven percent below its all-time high.

[ON SCREEN: pause on the BONK verdict while the script waits, then JUP runs.]

> Now JUP, Jupiter — same command, different address. Seventy out of a hundred — low risk, but only just. Steadier price, bigger market cap — and the weakest pillar this time is holder concentration, which the agent marks unverified. Same scorecard, two different stories.

[ON SCREEN: let the JUP verdict sit for a beat before moving on.]

## 2:20–3:00 — How the score works + close

[ON SCREEN: terminal showing the JUP score block, or the README rubric table.]

> How the score works: five pillars — liquidity, market size, volatility, trading activity, and concentration. Seventy and above is low risk, forty to sixty-nine is medium, below forty is high. All the data comes from CoinGecko's free public API. One honest limit: without the Analyst API key, holder concentration can't be verified yet, so the agent scores that pillar neutral and labels it unverified, instead of inventing holder data. The code is public on GitHub — link below. Data by CoinGecko API. Check before you ape.

[ON SCREEN: end card — repo URL + "Data by CoinGecko API". Cut by 3:00.]

---

## Honesty checklist (read before recording — do NOT claim these)

- [ ] Do NOT claim the agent verifies holders. The concentration pillar is
      **UNVERIFIED** in free mode and the script says so on screen.
- [ ] Do NOT quote a score the screen doesn't show. Scores are live; the
      numbers in this file are the 9 Dec rehearsal, not a promise.
- [ ] Do NOT claim the Analyst key is already integrated. The key is still
      pending; the onchain endpoints (`/info`, `/top_holders`) return 401
      without it. What the key will unlock is a future improvement, not a
      current feature.
- [ ] Do NOT present this as financial advice. The CLI prints that
      disclaimer itself; leave it visible in the recording.
- [ ] "Data by CoinGecko API" attribution must be visible (it is in the
      CLI output and in the end card).

## Rehearsal reference (9 Dec 2026, `./demo.sh`, free public API)

| Token | Contract | Price | MCap | 24h Vol | 7d / 30d | Score | Verdict |
|---|---|---|---|---|---|---|---|
| BONK | `DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263` | $0.0000019 | $167.03M | $16.87M | −12.55% / −31.69% | 65 | MEDIUM RISK |
| JUP | `JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN` | $0.200937 | $666.95M | $35.13M | −18.25% / −15.50% | 70 | LOW RISK |

Note the JUP verdict moved since 8 Dec (68 MEDIUM → 70 LOW) while BONK stayed
65 MEDIUM — that is the live-data story, and it is fine to mention if asked.
