# Purpose-First Outline

[中文](./README.zh-CN.md) | [Français](./README.fr.md) | [日本語](./README.ja.md)

**Purpose-First Outline** is an AI agent skill for building writing outlines through purpose-first reading. It keeps the agent anchored to your objective instead of immediate content or surface issues (which agents gravitate toward all the time!). It derives purposes before touching content, reads every source forward before assigning it a role, and pairs a structure script with an independent, context-free reviewer so the agent cannot skip steps or distort sources.

As a front-loaded writer, I prefer to organize everything up front so I can write straight through from the outline with minimal flipping back and forth across materials. This skill fits around your own argument design to give you a self-contained outline you can draft directly from.

## Why I made this skill

LLMs are great at generating solutions, yet poor at holding an overarching objective in mind. While humans read with questions when tackling theoretical or argumentative work, an LLM tends to work outward from whatever sits nearest at hand. We often admire how fast an agent can retrieve and reorganize information. Many front-loaded writers like me have tried doing all the mental labor up front, expecting the agent to turn annotated bibliographies, manuscripts, design notes, sketches, and test findings into a clean research-paper outline so we can write seamlessly without jumping back and forth across files. In practice, the result is usually terrible!

Subramonyam et al. ([CHI 2024](https://arxiv.org/html/2309.14459v2)) call this the **Gulf of Envisioning**: in unconstrained prompt-based chat, there is no shared middle layer between a user's goals and a model's output, making it hard both to turn abstract intent into prompts and to verify whether the output meets that intent. Another of my agent skill projects explores a related human–LLM cognitive mismatch — human thinking is *goal-directed and heuristic*, whereas an LLM is *context-bound and exhaustive* — so hierarchy and links across documents never fully carry over from user to agent. Left to draft an outline, the agent blindly stitches together whatever sits in the working folder without checking each document's own logic or how the pieces relate. The usual result is sophistical use of sources and bloated content.

![Gulf of Envisioning in Human-LLM Interaction (Subramonyam et al., CHI 2024, Fig. 3)](https://arxiv.org/html/2309.14459v2/llmModel.png)
*Figure 3 from Subramonyam et al. (CHI 2024), [Bridging the Gulf of Envisioning: Cognitive Design Challenges in LLM Interfaces](https://arxiv.org/html/2309.14459v2) (arXiv:2309.14459).*

Most existing writing skills try to solve this by importing popular templates — journal publication formulas or university writing-lab guides — which erode originality and resist customization. So I built a skill that keeps user agency first, using repeated purpose tracking to hold the outline to what you actually confirmed.

## When to use it

If your idea for a paper, chapter, or report is already complete, you can use this skill before organizing a single section. Hand it scattered chat logs, drafts, notes, and project records (coding criteria, data, results); it separates active files from superseded or abandoned ones and builds the outline strictly from your own framework.

It will not think for you. Every point in the outline must come from your existing ideas and materials: the agent never invents research questions, adds sections, or guesses over gaps, recording unsettled points as open questions instead. On every round — whether you revise, add material, or move to the next section — it sends back the full Purpose Table (covering the whole piece and every section) and waits for your sign-off before continuing. If your thinking is already settled and you only want to skip the chore of organizing, you can sit back and grab a cup of tea before writing. Even if parts of your piece are still unsettled, the skill still helps: by handing the Purpose Table back every round, it pinpoints exactly where you still need to make a decision.

## How the outline is built and checked

The workflow runs in seven steps, matching sections 1–7 of the working file. The first two steps lock down your framework and purposes before any content is written.

**Step 1 — Collect the framework.** The agent inventories every in-scope file and conversation by date and status (current, superseded, or abandoned) so outdated drafts stay out. It then sorts the substance into five framework-card types: verbatim settled wording, settled decisions, goals (keeping background reasons in a separate column so they never turn into extra tasks), open questions, and user corrections. Corrections are tagged `task-only` or `general`: general rules carry across pieces, while task-only rules stay confined to the current piece and are checked against cross-task leakage later.

**Step 2 — Derive and confirm the Purpose Table.** From the framework card, the agent builds a two-column Purpose Table for the whole piece and each section. **Purpose** states what the piece aims to accomplish and how each section serves that goal directly; **Means** states the concrete premises the reader must know or accept to get there. Whole-piece purpose can never be a finding or an answer to the research question, and sections serve the whole piece rather than one another. In an exploratory paper, for instance, the Introduction's *Purpose* is to show why the research question is worth asking (its *Means* lists the premises the reader must accept, such as why the phenomenon is real and existing accounts fall short), while the Literature Review's *Purpose* is to show the question remains unanswered and supply the needed concepts — each section's output naturally sets up the next. The agent pauses until you confirm, and on every later round it resends the full table — changed or not — and logs your confirmation in section 2 to prevent drift.

**Step 3 — Read sources forward.** Once purposes are confirmed, the agent creates a two-column source card for every paper, dataset, or document. Column A is written strictly from the original without consulting the Purpose Table or any draft outline (checked later by the independent reviewer): the source's own question, data and method, conclusion, what it argues against, and how much was actually read (full text, specific pages, or abstract). Column B then states which purpose row it serves and what it cannot do, with every claim grounded in Column A. Any source whose own work cannot support a purpose is marked unused and kept out of the outline, no matter how tempting a half-sentence looks.

**Step 4 — Write the outline and prune.** Process tracking and the finished outline live in two sibling files. Internal IDs (`M1` materials, `F1` framework, `P1` purposes, `S1` sources), cards, the outline filename, and per-point checks stay in `Purpose_Workfile_<piece>_<YYYY-MM-DD>.md`, while `Outline_<piece>_<YYYY-MM-DD>.md` stands alone with zero internal codes. In the outline, each section opens with its purpose, each paragraph heading states how that paragraph serves its section, each point is a complete sentence linked logically to the one before, and an annotated bibliography explains what each source does itself and what role it plays here. In section 4 of the working file, every kept point must pass a **deletion test** (if removing it does not break the paragraph's purpose, cut it), and any negation ("not X, rather Y") stays only if the negated claim appears in the piece or its sources, avoiding straw-man arguments.

**Step 5 — Run three checks in order.** Once drafted, the agent runs three gates:

- **Structure script (`scripts/check_workfile.py`).** Using only the Python 3 standard library, it reads the outline filename from section 4 and checks both files for missing sections or completion records, placeholders ("same as above", "TBD", etc.), broken `M/F/P/S` references, uncited or unused source cards, uncovered Purpose Table sections (unless deferred by a settled decision), missing check-table rows, unconfirmed purpose rounds, reader-takeaway prefixes written into the Purpose column, and leaked internal codes.
- **Independent reviewer (`references/checker_prompt.md`).** The agent spawns a brand-new, non-forked subagent with zero prior conversation and passes only the working file, outline, and original source paths — anything unwritten counts as undone. It grades eight pass/fail checks: whole-piece purpose; section and paragraph purposes; framework integrity (no superseded/abandoned sources, no open questions treated as settled, no leaked task-only rules); spot-checking at least two source cards against originals so Column A is accurate and free of references to this piece; Column B grounded in Column A; standalone readability and honest deletion tests (testing genuine failure rather than restating the point); sourced negations; and full coverage of purposes.
- **Top-down self-check.** The agent walks from whole piece → section → paragraph → point, checking coverage, whether each section would fail without each paragraph, deletion tests, and every rule or number against the latest project records (coding criteria, data, or results) rather than memory or old drafts.

Any failure sends work back to the originating step and reruns all three checks.

## Handing off to draft, and handling corrections

**Step 6 — Hand off with purpose (or draft paragraph by paragraph).** If no separate writer is involved, section 6 logs no handoff. Otherwise, you can hand the standalone outline straight to a colleague or another agent, asking them to read cited sources from the beginning and write each point to do its job; when the draft returns, the agent checks every point against original sources and project data for accuracy and purpose fit. When drafting directly with an AI agent, the skill writes one paragraph at a time — copying the paragraph's purpose first and checking every sentence against it immediately — so one mistake never snowballs into a chain of errors. For bilingual writers who check prose side by side, it drafts in your target language first and then translates the finished text into the other language.

**Step 7 — Fix errors from the root.** Whenever you flag a mistake, the agent never patches just that line. It traces the error to its origin (framework → step 1, purpose → step 2, source reading → step 3, outline content → step 4, handoff → step 6), explains the downstream impact, waits for your agreement, and redoes everything from that step down (rerunning step 5 whenever steps 1–4 change).

## Installation and usage

Works in any agent environment that supports `SKILL.md`-based skills and fresh subagents (such as Claude Code, Codex, or Antigravity):

1. Clone or download this repository into your agent's skills directory (for example, `~/.agents/skills/purpose-first-outline/` or `~/.skills/purpose-first-outline/`).
2. Invoke `/purpose-first-outline` and point the agent to your notes, conversations, data, and sources.
3. The agent runs all three checks in step 5; you can also run the structure script manually anytime (pass only the working file, and it locates the sibling outline from section 4):

```bash
python3 scripts/check_workfile.py <path-to-working-file>
```

Exit code `0` means all structural checks pass; `1` prints every missing item, placeholder, broken ID, count mismatch, or unconfirmed round.

Aside from the READMEs, the skill consists of four files and works for writing in **any language**: all conversation, Purpose Tables, working-file contents, and the standalone outline stay in your language, while the working-file template uses a standard English schema for reliable script validation (with backward compatibility for legacy Chinese headers):

- `SKILL.md`: seven-step workflow rules, completion criteria, and paragraph-by-paragraph drafting guide
- `templates/workfile.md`: working-file template (standard English schema, steps 1–7)
- `scripts/check_workfile.py`: multilingual Python 3 structure checker (stdlib only)
- `references/checker_prompt.md`: audit prompt for the fresh-context review subagent
