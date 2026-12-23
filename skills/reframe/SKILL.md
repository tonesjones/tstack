---
name: "reframe"
description: "Run with /reframe. Teaches the expert words for what the user is building, borrows words from neighboring fields that solved the same problem, then rewrites their description with them. Use only when the user types /reframe or asks for the right terms or vocabulary for their project or idea. Not for explaining how code works (teach) or editing prose (unslop)."
---

# Reframe

Version: 1.0.0 (2026-12-23)

Teach the user the expert words for what they are building. Start from their own files, code, and description, not a summary. If none of those are in the session, ask for a description first.

If their description could name more than one problem, first list the two or three problems it could be. Give each the one term that names it and the sign that would tell it apart from the others. Then teach the words for the most likely one and say why you picked it.

1. **Terms.** Give 8 to 12, ranked by how much each would change what gets built. For each, give:
   - the word and its meaning in one plain sentence
   - the part of their description it names
   - one real project, paper, or system that uses it that way, with a link
   - what it lets them ask an agent for
2. **Neighboring fields.** Pick 2 or 3 that solved the same shape of problem under other names. For each, say what carries over, where the analogy breaks, and which terms come back.
3. **Gaps.** Name what they didn't mention but should care about.
4. **Rewrite.** Rewrite their description with the new words.

Open every link and confirm it uses the term that way. Cut any citation you can't confirm. If you can't open links in this session, give no links and say the terms are unchecked. No padding.
