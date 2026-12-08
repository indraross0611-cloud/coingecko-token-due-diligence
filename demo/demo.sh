#!/usr/bin/env bash
# Demo rehearsal runner — Token Due-Diligence Agent (CoinGecko x Superteam, Idea A)
#
# Runs the agent LIVE on two real Solana tokens (BONK, then JUP) using only
# the free public CoinGecko API. Read-only, no wallet, no trading, no API key.
#
# Usage:
#   ./demo.sh                 # run both live demos, watchable pace
#   ./demo.sh 2>&1 | tee demo-run-YYYY-MM-DD.txt   # save a rehearsal log
#
# For the screen recording, run this in a terminal with a large font and
# follow DEMO_SCRIPT.md for the voiceover. The sleeps are there so the
# recording is watchable — do not remove them.

set -euo pipefail

# Always run from the project root (parent of demo/), wherever we are called from.
cd "$(dirname "$0")/.."

BONK="DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263"
JUP="JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN"

banner() {
  echo "======================================================================"
  echo "$1"
  echo "======================================================================"
}

banner "TOKEN DUE-DILIGENCE AGENT — LIVE DEMO (CoinGecko data, free public API)"
echo "Read-only. No wallet. No API key. Data by CoinGecko API."
echo
sleep 3

banner "LIVE RUN 1 of 2 — BONK (Bonk)"
echo "Contract: $BONK"
echo
python3 agent.py "$BONK"
echo
echo "[pause — let the verdict sink in]"
sleep 5

banner "LIVE RUN 2 of 2 — JUP (Jupiter)"
echo "Contract: $JUP"
echo
python3 agent.py "$JUP"
echo
banner "DEMO COMPLETE — both tokens scored live from CoinGecko data"
echo "Honest limit: holder concentration is UNVERIFIED without the Analyst"
echo "API key — the agent says so on screen instead of inventing holder data."
