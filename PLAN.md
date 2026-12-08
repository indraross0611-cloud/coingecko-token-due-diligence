# PLAN — Token Due-Diligence Agent (CoinGecko x Superteam)

Status: **scaffold working, tested live 8 Dec 2026.** Nothing submitted,
nothing pushed.

## Deadlines (verified 8 Dec 2026)

- API access form: **12 Dec 23:59 UTC = 13 Dec 06:59 WIB** (Tally form,
  submitted/pending — check status with the browser task)
- Submit repo + 3-min demo: **15 Dec 23:59 UTC = 16 Dec 06:59 WIB**
- Winners announced: 22 Dec 2026
- Prizes (this track): 1st $3,000 USDC + API Lite 1 yr, 2nd $2,000,
  3rd $1,250; 4th/5th API Analyst only. 292 submissions already
  (8 Dec) — expect the field to be crowded.

## Done

- [x] CoinGecko endpoint research (free vs key-gated, verified live)
- [x] `agent.py` — stdlib-only CLI, transparent 0–100 rubric, 5 pillars
- [x] Live tests: Wrapped SOL 79 LOW, BONK 65 MEDIUM, JUP 68 MEDIUM
- [x] Error paths: bad address (exit 2), unknown token 404 (exit 3),
      429 retry with backoff (exit 4 after retries)
- [x] `--json` output mode
- [x] README + demo script outline + sample outputs in `examples/`

## Remaining

### 1. API key integration (needs the Tally form result)
- [ ] Confirm the Analyst key arrived (check the email used in the form:
      kedaimastani@gmail.com) and test with
      `COINGECKO_API_KEY=... python agent.py <BONK address>` — expect
      `data mode: Pro/Analyst key` and `onchain_verified: true`.
- [ ] Verify the onchain response shapes live (`/info` attributes:
      GT Score field name, holder-distribution keys, mint/freeze flags)
      and fix the defensive parsing in `score_concentration()` to the
      real field names. **Currently that code path is untested** — it
      has never run against a real key.
- [ ] Wire in `/top_holders` (top-10 share) into the concentration
      pillar once its shape is confirmed.
- [ ] Re-run all three examples with the key and save as
      `examples/*-with-key.txt`; the before/after (UNVERIFIED → real
      holder data) is strong demo material.
- [ ] If the key does NOT arrive by 13 Dec: ship the free-mode version
      as-is — it is complete and honest about the unverified pillar.
      Do not fake holder data.

### 2. Demo video (3 min, script outline in README.md)
- [ ] Record terminal runs (BONK + one HIGH RISK / unknown token).
      Use a small-cap Solana token for the HIGH RISK run — pick one
      live at recording time and keep its output in `examples/`.
- [ ] One simple architecture diagram (address → CoinGecko → rubric →
      verdict). No AI-generated imagery with text.
- [ ] Voiceover + edit to ≤3:00. Upload unlisted, link in submission.

### 3. Repo + submit checklist
- [ ] **BLOCKER — GitHub kedaimastani is SUSPENDED** (confirmed 7 Dec
      2026, banner: "Access to your account has been suspended due to
      a violation of our Terms of Service"). Submission requires a
      **public GitHub repo**. Decision needed from Indra, before
      13 Dec ideally:
      - (a) file a GitHub appeal and hope it is reinstated in time, or
      - (b) submit from a teammate's GitHub account / a new account
            (check Superteam rules on team submissions first).
      Do NOT push anywhere until this is decided.
- [ ] When the repo destination is settled: `git init`, add files,
      first commit, push to the public repo. Include README, LICENSE
      (MIT), `agent.py`, `examples/`, `.env.example`.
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
- **Key delay:** onchain holder data is the main differentiator vs a
  plain price lookup. Free mode is shippable but weaker.
- **Crowded track:** 292 submissions on 8 Dec. The honest
  "auditable score + UNVERIFIED label" angle is the pitch — do not
  oversell what the free tier can prove.
