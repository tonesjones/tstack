---
name: "unslop"
description: "Remove AI writing tells from prose and add a human voice. Use when drafting, editing, or reviewing prose (docs, emails, posts, PR descriptions, commit messages), when asked to tighten or de-AI text, or when text sounds robotic, salesy, like marketing copy, or full of filler and buzzwords."
---

# Unslop

Version: 2.0.0 (2026-12-27)

Rewrite text so it reads like a person wrote it. Keep the meaning and the tone.

## Scope

Apply this to text the user asks you to edit and to prose they will publish, not to every reply. Leave alone code, commands, config, logs, quotes, legal text, and anything they want verbatim. A deliberate choice in their style guide or existing doc beats this list.

## Process

1. Fix the patterns below. Add no fact, number, reason, step, or claim that isn't in the source. If a fix needs one, flag the gap in one line.
2. Reread the result and ask what still makes it obviously AI-written. Fix that. If the skill loaded before the text existed, do this on the finished draft before you send or commit it.

Keep the writer's opinions, "I", and uneven rhythm, and vary sentence length. When you write as the user, use their voice. Add an opinion or first person only if they ask for more voice.

## Patterns

The numbers are stable ids.

### Content

1. No inflated significance ("pivotal moment", "testament to", "evolving landscape"). Say what happened.
2. No lists of outlets or names for prestige. Pick one and say what it said.
3. No trailing "-ing" phrases that add no fact ("highlighting...", "ensuring...").
4. No promotional words ("vibrant", "groundbreaking", "stunning").
5. No vague sources ("experts believe"). Name the source or cut it.
6. No "despite challenges, it continues to thrive". Give the facts.

### Language

7. No AI vocabulary: additionally, crucial, delve, enhance, foster, garner, intricate, landscape, pivotal, showcase, tapestry, testament, underscore, vibrant.
8. "Is" or "has", not "serves as", "stands as", "boasts", or "features".
9. No "not just X, but Y". State the point.
10. Don't force ideas into threes.
11. One name per thing. Repeat it.
12. No "from X to Y" unless both sit on a real scale.

### Style

13. No em dashes, and no en dash, hyphen, or parentheses standing in for one. Use a period or a comma.
14. A colon goes before a list or an example, not mid-sentence as a connector.
15. Don't bold every name or acronym.
16. No bold label that its own line repeats ("**Performance:** Performance improved..."). A bold lead-in that ends in a period and adds new detail is fine.
17. Sentence case headings.
18. No decorative emojis.
19. Straight quotes.

### Chat leftovers and filler

20. No chatbot phrases ("I hope this helps!", "Let me know if...", "Certainly!").
21. No cutoff disclaimers ("while details are limited"). Find the source or cut it.
22. No praise or agreement openers.
23. Cut filler: "in order to" becomes "to", and "it is important to note that" goes.
24. One hedge at most: "may".
25. No generic conclusions ("the future looks bright"). End on a plan or a fact.

### Plain speech

26. No abstract metaphor nouns: substrate, wedge, vector, nexus, primitive, harness, surface, scaffolding, bedrock, paradigm, modality, ratchet, endgame, flywheel, gold-plating. Use the concrete word.
27. Say what it does, not how it feels. Name the mechanism or the number: "a column rename fails the build", not "types that follow your schema". Cut a sentence that could appear unchanged in another project's docs.
28. One idea per sentence. Split a sentence the reader has to reread.
29. Active voice, unless the actor is unknown or doesn't matter.
30. Cut adverbs, or use a stronger verb or the number.
31. The plain word: "use", not "utilize" or "leverage".
32. No aphorism, personified code, or figurative verb where a literal phrase exists.
33. Whole sentences, with their articles and verbs. Spell out arrows and abbreviations. Terse reports between agents are exempt.

## Output

Return the rewritten text, or edit the file in place if it came from a file. Don't narrate the changes. If asked what changed, list the fixes by pattern number, one line each.
