# Tokenomics: the cost model

Read this only when it's unclear whether delegating a task pays off.

## Prices (per million tokens, Claude API list prices)

| Model | Input | Output | Cache read | Cache write (5 min / 1 h) |
|---|---:|---:|---:|---:|
| Fable 5.2 | $8.00 | $40.00 | $0.20 | $10.00 / $16.00 |
| Opus 5.5, Opus 5.6 | $4.00 | $20.00 | $0.20 | $5.00 / $8.00 |
| Sonnet 5.5, Sonnet 5.6 | $2.00 | $10.00 | $0.10 | $2.50 / $4.00 |
| Haiku 5.5, prompt ≤ 100K tokens | $0.10 | $0.50 | $0.01 | $0.125 / $0.20 |
| Haiku 5.5, prompt > 100K tokens | $0.50 | $2.50 | $0.05 | $0.625 / $1.00 |

The 5.6 prices were checked 2026-12-21 against the `claude-api` skill's model
and prompt-caching references. All other rows were checked 2026-11-10 against https://claude.com/pricing, the API
prompt-caching docs
(https://platform.claude.com/docs/en/build-with-claude/prompt-caching), and
Anthropic's model-choice guide
(https://claude.dev/blog/which-claude-model-should-you-build-with/). Cache
writes cost 1.25x input for 5 minutes and 2x for 1 hour on every model. Cache
reads cost 0.1x input on Haiku, 0.05x on Sonnet and Opus 5.5 or later, and 0.025x
on Fable 5.2. Refresh from the official pricing page
(https://claude.com/pricing) when models change. On a
subscription plan these translate into usage-limit consumption rather than
dollars, but the ratios still hold.

## Cache facts that drive routing

- **Caches are per model and per prefix.** A subagent never reuses the main
  session's cache. It pays to write its own system prompt, tool schemas,
  CLAUDE.md (`worker` only; the Haiku agents skip it), and brief before doing
  any work. Count on a few thousand to ~10K
  tokens of fixed overhead per spawn.
- **Switching the main session's model cold-starts everything.** The whole
  conversation is re-written to cache at the new model's write price. Use
  subagents, never `/model`, to reach cheaper tiers mid-task.
- **Warm re-reads are cheap.** Opus 5.5 or later and Fable 5.2 read cached context
  at $0.20/MTok, twice the $0.10 of Sonnet 5.5 or later but a tenth of Sonnet's fresh input.
  Re-reading what Main already holds is not the expensive part.
- **But context is re-read every turn.** Anything that lands in the main
  context (file contents, tool output, subagent reports) is paid for again on
  every later turn. Bulky reading done inline costs once to read and then keeps
  costing.
- **The cache expires** after its TTL, refreshed on every read. In Claude Code
  on a subscription within plan usage, the main conversation gets 1 hour and
  subagents get 5 minutes. On an API key, a cloud provider, or usage credits,
  both get 5 minutes. `promptCacheTtl` and `subagentPromptCacheTtl` override
  either (https://code.claude.com/docs/en/prompt-caching, checked 2026-10-05).
  A session idle past its TTL pays the write price again on its next turn.
- **Break-evens (from 2026-12-23).** Delegating costs a cold start, a brief, a
  report, and a review: an estimated $0.15 for Sonnet and $0.06 for Haiku with
  Main on Opus. Against that, each 1K output tokens moved from Opus saves $0.01 on
  Sonnet or almost $0.02 on Haiku, and each 1K of new input saves about $0.005
  or $0.008 (Main writes a 1-hour cache at $8/MTok, a subagent a 5-minute one).
  So Sonnet pays from about 15K output tokens or 27K read, and Haiku from about
  3K or 8K. With a 5-minute Main cache ($5/MTok), 1K of input saves only $0.0025
  or $0.005, so the read break-evens rise to about 60K and 12K. The gate counts
  finished text only. Total output, with thinking and
  checks, ran at two to three times the finished text in the evals, so 10K
  finished is safely past Sonnet's 15K. The overhead figures are estimates, not
  measurements. Re-reads in a long session lower the read limits.
- **What the evals showed (2026-12-22, version 1.10.0, 18 runs).** On
  average, the skill cost more than Opus alone on all three jobs, and every run
  passed. Loading it
  and logging cost about $0.16 with no delegation. On 24K tokens of extraction,
  Haiku cost $0.01 to $0.03 but Main still spent as much as doing it alone,
  because it rechecked every fact. On a coding job, Sonnet cost $0.33 and Main
  still spent $0.84 to $0.97 against $1.03 alone. See `evals/tokenomics/`.
- **Retest (2026-12-23, version 1.11.0, 9 runs).** Cheaper than 1.10.0 on every
  job, and close to Opus alone. Haiku extraction averaged $0.48
  against $0.53, with overlapping runs. Two of those three runs still checked
  every fact; the one that sampled cost $0.37. The coding runs judged themselves
  under the Sonnet gate (about 6K to 7K of finished code) and stayed inline, so
  that gate is still an estimate. The gate's wording and the "stop if the sample
  is clean" rule were tightened after these runs.
- **Minimum cacheable prefix** is 512 tokens on Fable 5.2, Opus 5.5 and 5.6,
  Sonnet 5.5 and 5.6, and Haiku 5.5. Shorter prefixes silently don't cache.
- **Effort is Main's cheapest lever.** Thinking tokens bill as output at Main's
  price. On Opus 5.5 or later, Sonnet 5.5 or later, Haiku 5.5, and Fable 5.1 or later with an
  API key or a Claude subscription (not Bedrock, Google Cloud, or a Claude
  apps gateway), changing effort mid-session keeps the cache (Claude Code
  prompt-caching docs, checked 2026-12-21). On other models it re-reads the
  whole context uncached.
- **Forks read Main's cache.** A fork inherits Main's system prompt, tools, and
  history, so its first request is a cache read, not a cold start. Each fork
  turn re-reads that whole context at Main's cache price, so a fork saves
  Main's context growth, not per-turn cost.
- **Codex is off Claude's budget.** The skill routes to Codex only when the
  user asks for it. A Codex run bills the person's ChatGPT
  plan. Claude pays for the brief (Main output), the printed result (Main
  input, then re-read every later turn), and the review. The bridge prints at
  most 8,000 characters, about 2K tokens, and saves the rest to a file.

## Haiku 5.5 specifics

- **Price cliff at 100K prompt tokens.** A request whose prompt is over 100K
  tokens is billed at the higher row, 5x per token. A subagent's prompt grows
  with every file it reads and every turn it takes, so a long Haiku run can
  cross the line partway through. The skill caps Haiku packages at about 60K
  tokens of reading to stay clear of it.
- **Tokenizer.** Haiku 5.5 counts the same text as about 30% more tokens than
  Main's estimate. Size estimates use Main's count; the
  cap allows for the difference.
- **Effort.** Thinking tokens bill as output. Going from low to medium effort
  more than doubles output tokens per attempt (claude-api migration guide). At
  $0.50/MTok that rarely matters; pick the level for quality, not price.

## Break-even rule of thumb

Delegate when the task's **new input + output** is large compared to a
subagent's fixed overhead (cold prefix + brief + returned summary). Keep it
inline when the task is small or its inputs are already in the main context.

Inline Opus cost ≈ new input × $8 ($5 with a 5-minute cache) + output × $20 + (growth of the main context × $0.20 × remaining turns)

Subagent cost ≈ (overhead + new input) × tier input price + output × tier output price + brief written by Opus × $20 + Opus review

For Haiku, multiply the subagent's token counts by about 1.3 for the tokenizer.

## Worked examples

Main writes a 1-hour cache in these examples, and subagents a 5-minute one.

**Bulk task: read ~40K tokens of files, write ~5K tokens.**
- Inline Opus: ~$0.32 to read + ~$0.10 to write ≈ **$0.42**. The 45K then stays
  in context: about another $0.01 per later turn, roughly $0.27 more over 30 turns.
- Sonnet `worker`: ~50K input incl. overhead ≈ $0.10–0.13, 5K output ≈ $0.05,
  brief and ~300-token report ≈ $0.01 ≈ **$0.17**, and the main context grows by
  only the report.
- Haiku `grunt`: ~65K tokens by Haiku's count, written to cache and re-read over
  its turns ≈ $0.015, ~6.5K output ≈ $0.003, brief and report ≈ $0.01 ≈
  **$0.03**. A third of that is Main's brief and report. Only if the task is
  pattern-following and objectively checkable.
- Inline Fable 5.2: ~$0.64 to read (written to cache at $16/MTok) + ~$0.20
  to write ≈ **$0.84**, then about $0.27 more over 30 turns. The same Sonnet
  `worker` package costs about $0.18, because only the brief is written at
  Fable's price.
- Codex Luna (Main on Opus): the run bills ChatGPT. Claude pays a ~300-token
  brief ≈ $0.006 and a ~1.5K-token result read once and re-read for 30 turns ≈
  $0.021, so ≈ **$0.03** before review. Checking ten cited excerpts of about
  300 tokens each adds about $0.04.

**Search: find every caller of a function, ~12K tokens of grep output and excerpts, 5-line answer.**
- Inline Opus: ~$0.10 to read, then the 12K stays in context: about
  $0.07 more over 30 turns ≈ **$0.17**.
- Haiku `Explore`: ~26K tokens incl. overhead ≈ $0.005, ~100-token brief ≈
  $0.002, ~150-token report re-read for 30 turns ≈ $0.002 ≈ **$0.01**. Haiku
  wins by more than 10x, and Main's context stays small.

**Small task: a 20-line edit in a file already in context.**
- Inline Opus: ~300 output tokens ≈ **$0.006**.
- Haiku `scout`: ~200-token brief ≈ $0.004, plus the subagent re-reading the
  file and a report ≈ **$0.006+**. A tie at best, and inline needs no review.
  On Sonnet the cold start alone adds ~$0.02. Inline wins.

**Escalation:** a Haiku attempt that fails and is redone by Sonnet costs both
runs plus Main's review of the failure. On Haiku 5.5 the failed run itself is
cheap; the waste is Main's second brief, the review, and the delay. Route down
only when "done when" is objective.
