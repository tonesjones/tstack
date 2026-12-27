# Tokenomics: Fable, Sonnet, forks, and Codex

## Main on Fable

Fable's output costs twice Opus's, so delegation pays sooner. These limits are estimates from list prices; no eval has tested them.

| To | Writes more than | or reads more than | and |
|---|---|---|---|
| Opus (`general-purpose`, `model: opus`) | ~15K tokens | ~25K tokens | the agent has to make choices a brief can't settle |
| Sonnet (`worker`) | ~8K tokens | ~15K tokens | the plan settles the approach |
| Haiku | ~2K tokens | ~5K tokens | it is routine and checkable |

The read limits assume Main's 1-hour cache. With a 5-minute cache, double them.

If you can't tell Sonnet from Opus, draft the brief: one that needs more than a few lines of "if you find X, do Y" is an Opus task. An Opus agent needs the report format and stop rule in its brief. In an escalation, Opus comes after Sonnet at high effort. The built-in `Explore` doesn't run on Haiku here either; see `gotchas.md`.

## Main on Sonnet

Sonnet work stays inline. Delegate only Haiku work, at the limits in `SKILL.md`. Flagged tasks stay on Main.

## Forks

A fork (`subagent_type: "fork"`) runs on Main's model and reads Main's warm cache, so it has no cold start and no saving per token. Use one only when a task needs Main's context and produces bulky output that Main won't need again, such as a long debug loop.

## Codex

Off unless the user asks for it in this conversation; an installed CLI isn't enough. It bills their ChatGPT plan. Use the `codex-delegate` skill for self-contained work whose result is cheap to check and can wait minutes, with no MCP, connectors, or secrets. That skill picks Luna or Sol; flagged work goes only to Sol. Confirm each claim you repeat, and read write-run diffs in full. If the skill isn't available, say so and route without it.

## Caches

On a subscription within plan usage, Main's cache lasts 1 hour and a subagent's 5 minutes. On an API key, a cloud provider, or usage credits, both last 5 minutes, so Main should do its own tasks while an agent runs rather than sit idle.
