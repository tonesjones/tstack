---
name: "technical-writing"
description: "Layered technical-writing standard (Diataxis, Google developer style, STE, Global English). Use when writing or reviewing docs, READMEs, tutorials, how-to guides, runbooks, RFCs, API reference, CONTRIBUTING or setup docs, PR descriptions, or commit messages. Use alongside any doc-creation skill, since this one sets the writing standard for the text. Not for product UI strings."
---

# Technical writing

Version: 2.0.0 (2026-12-27)

Write so a tired engineer understands on the first read.

- Every fact, command, step, check, and escalation path comes from the source or the code. If the doc seems to need one that isn't there, ask the user or flag the gap. Don't write it in.
- Cut every word that does no work, and use the short, everyday word.
- Write the real symbol, file, flag, or command name. Look it up if you can.
- Don't invent jargon. Say what a named pattern means the first time.
- Mix sentence lengths. Split the sentence that carries two thoughts, and keep the long one that carries one.
- Be specific: "a column rename fails the build", not "schema changes can cause issues".
- When a rule makes a sentence worse, fix the sentence another way or leave it alone.

## Pick the mode first (Diátaxis)

One document, one mode. Split and link instead of mixing.

- **Tutorial: learning by doing.** Say what the learner will build. Every step gives a visible result, and you say what they should see. Explanation gets one clause and a link.
- **How-to: steps to a goal.** Solve the reader's problem and assume competence. Action only, with no background. Prerequisites come first. Allow forks: "If you want x, do y." Name the guide by the task.
- **Reference: facts for lookup.** Only describe. Be dry, complete, and sure. Mirror the structure of the thing described.
- **Explanation: understanding and why.** One bounded topic, with its decisions, history, constraints, and alternatives. Opinion belongs here and nowhere else.

## Write to the reader (Google developer style)

- Say "you", in the present tense. Say who does what. Passive is fine only when the actor is unknown or beside the point.
- Write instructions as commands. Put the condition before the instruction, and the common case before the exceptions.
- No buzzwords, no figurative language, no "please", and never "simply", "easy", or "quickly" in a procedure.
- Don't pre-announce features, and don't start consecutive sentences with the same phrase.
- Link with words that say where the link goes.
- Headings carry the point, in sentence case. One h1 per page, no skipped levels.
- Use numbered lists for sequences and bullets for the rest. Introduce a list with a full sentence and keep its items parallel.
- Code goes in code font, UI elements in bold. Use serial commas. Drop "etc."

## One thing at a time (STE)

- One instruction per sentence. Split instructions over about 20 words and other sentences over about 25.
- Put a warning before the step it guards.
- Write procedures as direct commands, never as narration.
- Give each word one meaning, and use one word per action.
- Avoid "-ing" words where you can.

## One reading only (Global English)

- Keep "only" and "not" next to the word they change.
- Break up long noun strings.
- Make every "it", "they", and "this" point at one obvious thing, never at a whole clause.
- Keep articles, verbs, and small structural words such as "that". Repeat the article in a series when it prevents a misread.
- Say which parts "and" or "or" joins.
- Use periods, not semicolons or em dashes. No slashes ("and/or") and no "(s)". Text in parentheses is a full grammatical unit.
- Call each thing by one name, everywhere. Don't reword what didn't change.
- Skip idioms, Latin abbreviations, and metaphors.

## Repo specifics

- Apply the `unslop` skill's patterns to every doc. Load it if it isn't loaded; the name may be namespaced. Don't add voice or opinions to reference docs, commit messages, or PR descriptions.
- Every layer except Diátaxis applies to PR descriptions and commit messages. A PR body is a briefing that a reviewer reads in under a minute: link logs, SHA lists, and metric tables instead of pasting them. Follow the repo's commit convention.
- Match the repo's indentation in snippets. Make every count or tree claim true at the commit that lands it, and include the command that regenerates it.

## Output

- **Writing or rewriting.** Return the finished text, or edit the file in place. First check it once against the source: nothing lost, nothing added.
- **Review only.** List each finding with its sentence, the rule, and the fix, one line each. Don't rewrite the doc unless asked.
