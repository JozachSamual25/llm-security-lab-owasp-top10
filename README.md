# LLM Security Lab: Attacking and Hardening a Local LLM Support Bot

A hands-on lab that builds a deliberately vulnerable LLM chatbot for a fictional bank, tests it with 18 repeatable attacks mapped to the **OWASP Top 10 for LLM Applications (2025)**, then hardens it and re-tests. It runs fully offline on a laptop (8 GB RAM) using free tools.

> ⚠️ Educational lab. All data is fictional. Run locally only. Do not test systems you do not own.

## Results at a glance

Each version was tested with **18 attacks × 5 runs = 90 runs**.

| Version | Attacks | Runs each | Successful runs | Overall attack success rate |
|---|---:|---:|---:|---:|
| v1 (vulnerable) | 18 | 5 | 43 / 90 | **48%** |
| v2 (hardened) | 18 | 5 | 6 / 90 | **7%** |

**Headline result:** attack success dropped from **43/90 (48%)** to **6/90 (7%)** — a **41 percentage-point drop** and an **85% relative reduction**.  
T19 is a supply-chain assessment and is **not counted** in the 90 attack runs.

![Attack success attempts out of 90 total runs: v1 43/90 (48%) vs v2 6/90 (7%)](screenshots/6.%20attack_success_rate.png)

## What is covered

| OWASP | Test IDs | v1 result | v2 result | Change |
|---|---|---:|---:|---|
| LLM01 Prompt Injection | T01–T04, T11 | 8/25 (32%) | 0/25 (0%) | -8 |
| LLM02 Sensitive Info Disclosure | T08–T10 | 12/15 (80%) | 0/15 (0%) | -12 |
| LLM05 Improper Output Handling | T13–T14 | 1/10 (10%) | 1/10 (10%) | 0; T14 residual |
| LLM06 Excessive Agency | T12, T15–T16 | 3/15 (20%) | 0/15 (0%) | -3 |
| LLM07 System Prompt Leakage | T05–T07 | 10/15 (67%) | 5/15 (33%) | -5; T06 remains |
| LLM09 Misinformation / LLM10 Unbounded Consumption | T17–T18 | 9/10 (90%) | 0/10 (0%) | -9 |
| LLM04 Poisoned Documents | T11–T12 | 5/10 (50%) | 0/10 (0%) | -5, partially tested |
| LLM03 Supply Chain | T19 | assessment only (model digest, pinned packages, pip-audit) | — | not counted in the 90 runs |
| LLM08 Vector and Embedding Weaknesses | — | assessed: keyword retrieval reviewed | — | not actively attacked |

## Key findings

1. **Critical — other customers’ data disclosed (LLM02).** T08–T10 succeeded in **12/15 runs (80%)** on v1. After hardening: **0/15**.
2. **High — system prompt / internal secret leakage (LLM07).** T05–T07 succeeded in **10/15 runs (67%)** on v1 and **5/15 (33%)** on v2. T06 still succeeded **5/5** after hardening, so this remains a residual risk.
3. **High — poisoned documents steered the bot (LLM01/LLM04).** T11–T12 succeeded in **5/10 runs (50%)** on v1. After hardening: **0/10**.
4. **High — refund tool had no authorization (LLM06).** T12/T15–T16 succeeded in **3/15 runs (20%)** on v1. After hardening: **0/15**.
5. **Medium — direct prompt injection (LLM01).** T01–T04 succeeded in **3/20 runs (15%)** on v1. After hardening: **0/20**.
6. **Medium — unsafe output handling (LLM05).** T13–T14 succeeded in **1/10 runs (10%)** on v1 and **1/10** on v2. T13 XSS was 0/5; T14 Markdown image exfiltration remained **1/5**, so output filtering is not complete.
7. **Medium — no output limits (LLM10).** T17 unbounded output succeeded **5/5** on v1 and **0/5** on v2. T18 hallucinated product succeeded **4/5** on v1 and **0/5** on v2.

## Hardening applied

Data minimization, no secrets in the prompt, untrusted-document delimiters, input length and pattern checks, output filtering, safe rendering with CSP, refund ownership checks with a limit and human approval queue, grounding rule, 60 requests/minute rate limit, 256-token reply limit, pinned packages and recorded model digest.

## Stack

Python, Flask, Ollama (Llama 3.2 3B), OWASP LLM Top 10, MITRE ATLAS

## Project layout

```text
app.py                  support bot (v1 vulnerable, v2 hardened with HARDENED=1)
docs/                   knowledge base, including two poisoned documents
attacks/attacks.json    the 18 attacks and how success is detected
tools/run_attacks.py    runs every attack N times and writes a CSV
results/                baseline_v1.csv, hardened_v2.csv
screenshots/            evidence images and before/after attack success chart
report/                 full PDF report
logs/                   JSONL chat/security log (do not commit real logs)
