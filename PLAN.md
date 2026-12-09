# PLAN — Token Due-Diligence Agent (CoinGecko x Superteam)

Status: **Analyst key received 9 Dec 2026, holder data verified live,
demo package updated to key-verified numbers.** Repo pushed (scaffold
+ demo). Nothing submitted yet.

## Deadlines (verified 8 Dec 2026)

- API access form: **12 Dec 23:59 UTC = 13 Dec 06:59 WIB** — SUBMITTED
  9 Dec 07:16 WIB, key received by email 07:17 WIB (Analyst access
  until 31 Dec 2026)
- Submit repo + 3-min demo: **15 Dec 23:59 UTC = 16 Dec 06:59 WIB**
- Winners announced: 22 Dec 2026
- Prizes (this track): 1st $3,000 USDC + API Lite 1 yr, 2nd $2,000,
  3rd $1,250; 4th/5th API Analyst only. 292 submissions already
  (8 Dec) — expect the field to be crowded.

## Done

- [x] CoinGecko endpoint research (free vs key-gated, verified live)
- [x] `agent.py` — stdlib-only CLI, transparent 0–100 rubric, 5 pillars
- [x] Live tests (no key, 8 Dec): Wrapped SOL 79 LOW, BONK 65 MEDIUM, JUP 68 MEDIUM
- [x] Live tests (Analyst key, 9 Dec 07:21 WIB): Wrapped SOL 69 MEDIUM,
      BONK 63 MEDIUM, JUP 62 MEDIUM — all verified onchain
      (`onchain_verified: true`)
- [x] Error paths: bad address (exit 2), unknown token 404 (exit 3),
      429 retry with backoff (exit 4 after retries)
- [x] `--json` output mode
- [x] README + demo script outline + sample outputs in `examples/`

## Remaining

### 1. API key integration — DONE 9 Dec 2026
- [x] Analyst key arrived by email 07:17 WIB (from Brian, CoinGecko;
      key stored in local `.env` only, gitignored, never in chat/code).
      Agent runs show `data mode: Pro/Analyst key` and
      `onchain_verified: true`.
- [x] Onchain response shapes verified live and parsing fixed in
      `score_concentration()`: `/info` returns `gt_score`,
      `holders.count` + `holders.distribution_percentage.top_10`
      (string percent), `mint_authority` / `freeze_authority`
      (`"no"` = disabled), `is_honeypot` (`"unknown"`/`"yes"`/`"no"`),
      `developer_holding_percentage`. First draft guessed wrong field
      names — corrected 9 Dec. `/tokens/{address}` carries NO holder
      fields. Key finding: BONK top-10 own 40.7% (1,015,306 holders,
      GT 56.6); JUP top-10 own 64.7% (824,836 holders, GT 89.6).
- [x] `/top_holders` shape confirmed live (returns `holders[]` with
      `percentage`) — NOT wired in: `/info` already gives the top-10
      share the rubric needs, so no extra call. Revisit only if the
      demo wants the single-largest-holder number.
- [x] All three examples re-run with the key and saved in place
      (`examples/*.txt`, `examples/bonk.json`); the before/after
      (UNVERIFIED → real holder data) is the strongest demo beat —
      the key made scores LOWER and more honest, not better.

### 2. Demo video (3 min) — package ready 9 Dec 2026, recording NOT done
- [x] `demo/DEMO_SCRIPT.md` — word-for-word narration, 317 words
      (≈2:07–2:26 at 130–150 wpm, 2:38 even at 120 wpm), timed sections
      0:00 problem / 0:20 what it does / 1:00 live runs / 2:20 score +
      close. Updated 9 Dec 08:39 WIB to the latest key-verified
      rehearsal (BONK 61, JUP 62, both MEDIUM) and to the honest
      framing: the key made scores lower, not better. Scores flagged
      as live (rehearsal numbers must be replaced by the on-screen
      number if they move).
- [x] `demo/demo.sh` — runnable rehearsal runner (BONK then JUP, headers
      + 5s pauses, no wallet). Banner adapts to the key: with the key it
      says "Analyst key loaded — holder data verified", without it the
      honest UNVERIFIED line (fixed 9 Dec 08:39 — the old banner wrongly
      said "free API only" even with the key). Live run 9 Dec 2026
      ~08:39 WIB WITH the Analyst key verified end to end, exit 0,
      log saved as `demo/demo-run-2026-12-09.txt`: **BONK 61/100
      MEDIUM RISK, JUP 62/100 MEDIUM RISK**. Run with the key loaded
      for recording.
- [ ] **Record the screen (human job, not agent):** large-font terminal,
      run `bash demo.sh` from `demo/` with the key loaded, voiceover
      per DEMO_SCRIPT.md, cut to ≤3:00. Upload unlisted, link in
      submission. Never show the key on screen.
- [x] Architecture diagram DONE 9 Dec 2026: `architecture.svg`
      (address → CoinGecko → rubric → verdict), plain hand-written SVG,
      rendered and visually checked — all text fits, no overflow.
      Referenced from README. Local-only until pushed.

### 3. Repo + submit checklist
- [x] **GitHub blocker RESOLVED 9 Dec 2026 (was: kedaimastani SUSPENDED).**
      Repo live at https://github.com/indraross0611-cloud/coingecko-token-due-diligence
      (public), scaffold pushed 9 Dec 04:26 WIB, commit `0b0e6a62`,
      10 files verified on `main`; demo package pushed 9 Dec 05:01 WIB,
      commit `b150541a`. Do NOT push further changes without Indra's
      approval (standing gate) — the key-verified updates in `agent.py`,
      `README.md`, `PLAN.md`, `examples/` and `demo/` are local-only
      until he says push.
- [x] LICENSE (MIT) added 9 Dec 2026 — Copyright (c) 2026 Indra Ross.
      Local-only until pushed.
- [ ] Submission needs (per Superteam Earn listing): public repo URL +
      3-min demo link. Submit only with Indra's explicit YES per item
      (standing approval-gate rule).
- [ ] Add "Data by CoinGecko API" attribution in repo + demo (already
      in CLI output and README).

### 4. Nice-to-have (only if time remains after 1–3)
- [ ] `--watch` mode: re-check a token every N minutes and alert on
      verdict change (feeds Idea B's scout angle).
- [ ] Batch mode: score a list of addresses from a file.
- [ ] Cache last response for 60s to stay well under the 30 calls/min
      free-tier limit when demoing repeatedly.

## Risks
- **GitHub suspension (above)** is the only hard blocker; everything
  else is buildable in free mode.
- **Key delay: RESOLVED 9 Dec 2026** — key arrived, holder data
  verified live. Analyst access ends 31 Dec 2026; the demo/submission
  do not depend on the key after that, but re-runs for the video must
  happen before the deadline, not after.
- **Crowded track:** 292 submissions on 8 Dec. The honest angle is
  now "auditable score + VERIFIED holder data" — the key made scores
  lower and more honest, which is the pitch. Do not oversell.
