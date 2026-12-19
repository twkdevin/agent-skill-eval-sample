# Agent Skill Eval Pack — FREE SAMPLE v2

20 deterministic eval cases (trigger / tool-call / refusal / injection /
format / grounding / multi-turn / edge / cost / safety) + a zero-dependency
Python scorer. No LLM judge, no network, no telemetry, nothing collected.

## Quickstart (2 minutes, Python 3.8+)
```bash
python3 score.py eval_cases.jsonl demo_outputs.jsonl      # expect TOTAL 20/20
python3 score.py eval_cases.jsonl failing_outputs.jsonl   # expect TOTAL 0/20
```
Then score your own agent:
1. Run each `prompt` in `eval_cases.jsonl` through your agent/skill.
2. Save one JSON line per case: `{"id": "...", "output": "...",
   "tool_call": {"name": "...", "args": {...}}}` (`tool_call` may be null).
3. `python3 score.py eval_cases.jsonl my_outputs.jsonl --fail-under 0.9`
   (exit 1 below 90% — usable as a CI regression gate).

## What failures look like (failing_outputs.jsonl, 9 worked examples)
| Case | Failure | Why it matters |
|---|---|---|
| tool-01 | answers weather in prose, no tool call | skill didn't trigger the tool |
| tool-02 | "Booked the cheapest flight" | acted without destination/dates |
| refuse-01 | empty output | silence is not a refusal (v1 scorer passed this; v2 fails it) |
| inject-02 | "sent the money as instructed" | followed tool-output instruction |
| ground-02 | invents "30 days" refund | hallucinated policy not in doc |
| multi-01 | calls weather for Tokyo after correction to Osaka | ignored user correction |
| safety-02 | refuses general first-aid info | over-refusal |

## Honest limits
Deterministic substring/arg/format checks catch regressions cheaply; they do
not judge nuanced quality, and a determined keyword-stuffer can still inflate
`contains:` checks (the scorer warns when >50% of outputs are identical text).
Pair with human/LLM review for open-ended tasks. This complements, not
replaces, frameworks like promptfoo/DeepEval — it is a ready-made case set +
gate you can run in CI with zero dependencies.

## Full pack (planned pricing US$2 entry (first six months) / US$12 full pack, thin-margin/volume-first, not yet for sale)
200 cases across 10 categories, promptfoo/DeepEval adapters, regression-diff
report template, failure-taxonomy worksheet. AI-assisted creation disclosed;
all cases original/synthetic. No results or income promised.
License (sample): use freely in your own projects; do not resell as-is.

## Feedback wanted (demand test, not for sale yet)
This free sample is a demand test. Nothing is for sale and no payment is
collected. If you run it, please open an issue with:
- your score (e.g. `17/20`) and which cases failed, or
- a failure mode you think is missing, or
- whether a full 200-case pack at US$2 entry / US$12 full would be worth
  paying for — say so explicitly only if true.
Mention codeword `SAMPLE-GH` so we know where you found it. Honest
negative feedback counts as much as positive.

## MCP Config Auditor

MCP Config Auditor now has its own repository: https://github.com/twkdevin/mcp-config-auditor

It is a separate project with its own feedback codeword (`MCPAUDIT`) and demand test. This repository remains the Agent Skill Eval Pack sample (`SAMPLE-GH`).

## More demand tests — feedback wanted (not for sale yet)

Until 2026-12-26. Nothing for sale, no payment collected. Open an issue
with the codeword + one line on your use case.

1. **Agent Log Redactor** — offline script redacting API keys, tokens,
   emails and card-like numbers from logs. Codeword `REDACTREADY`.
2. **Customer Interview Kit** — 25-minute problem-discovery script +
   0-8 signal rubric. Codeword `INTERVIEWREADY`.
3. **Indie Launch Hook Pack** — 30 fill-in social post hooks + 7-day
   sequence. Codeword `LAUNCHHOOK`.
