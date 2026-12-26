# Purpose-First Outline

[中文版 (Chinese)](./README.zh-CN.md)

Turn a complete but unorganized idea into a paper-ready, auditable outline — a purpose-first outlining and auditing workflow for AI agents.

## What makes this tool different

**Zero organization required up front.**  
As long as your idea for a paper, chapter, or report is complete, you can start right away — even if you have not organized a single section yet. Drop in scattered chat logs, rough notes, coding criteria, data, results, and half-abandoned drafts. The workflow sorts out what is current, superseded, or dropped, and grows a rigorous, evidence-backed outline straight from your own framework.

**No shortcuts on thinking.**  
This workflow only builds from what is genuinely in your thinking and materials. It does not invent research targets, sections, or arguments for you; whenever something is still unsettled, it records it as an open question instead of guessing. And **on every single round, it sends the entire updated Purpose Table back to you and refuses to proceed until you confirm it**. It takes over the chore of organizing a complete idea into a structure — while forcing your own logic to hold up at every step.

---

## The failure this workflow fixes

When AI agents draft long-form outlines, their direction of work is usually reversed: they build from whatever materials are at hand toward a purpose, instead of from the purpose toward the content. That reversal causes five compounding failures:

1. **Borrowed purposes.** The agent grabs whatever is nearest — the literal request, a research finding, or a constraint from a previous task — and builds the whole outline on a drifting foundation.
2. **Backwards reading.** Sources get assigned a claim before they are read, and the agent hunts the original text for a matching half-sentence that collapses at the first follow-up question.
3. **Padding by relevance.** Points enter the outline because they exist in the notes or touch the topic, even when removing them leaves the argument untouched.
4. **Purposeless handoffs.** When an outline is handed to a writer or another agent without paragraph purposes or what each source actually does, the writer can only expand labels mechanically and keep reading sources backwards.
5. **Silent skipping and spot-patching.** Across long sessions, the agent skips checks from memory or writes "same as above"; when corrected, it patches only the spot pointed at while leaving upstream flaws intact.

**Purpose-First Outline** brings state tracking, deterministic static checks, and fresh-context review from software engineering into academic and long-form writing — turning "from purpose to content" into an enforceable workflow.

---

## Core mechanisms

### 1. Ingest raw materials & version the framework (Step 1)
Before planning any section, the workflow builds a **Scope List** covering every message, draft, coding criterion, data file, and result in scope, tagging each with its date and status (`现行` current / `被 Mx 取代` superseded / `已放弃` abandoned) so dropped approaches and outdated rules stay out of the outline. Substantive items are then sorted into a five-type **Framework Card**:
- **Fixed wording** (`定稿表述`): verbatim settled text such as research questions or definitions
- **Settled decisions** (`已定决定`): choices already made in discussion or project records
- **Goals** (`目标`): what the author wants achieved (reasons recorded separately and never turned into tasks)
- **Open questions** (`待决问题`): unsettled points kept open and never treated as decided
- **Corrections** (`纠正`): user constraints tagged with scope (`本任务` task-only vs. `通用` general) so past tasks cannot leak into new ones

### 2. Separate Purpose from Means & resend the full table every round (Step 2)
The workflow derives the whole-piece purpose and every part's purpose strictly from the Framework Card, splitting two columns that are routinely conflated:
- **Purpose**: how this part serves the whole-piece purpose directly (what it delivers naturally becomes the starting ground for the next part).
- **Means**: what the reader must accept or know after reading this part.

The whole-piece purpose is never a finding or the answer to the research question, and the validation script explicitly blocks writing reader takeaways ("the reader must accept/know…") into the Purpose column. Every time the user sends a new message — whether the table changed or not — the agent updates the **complete Purpose Table**, marks this round's changes inside it, and waits for explicit confirmation before moving on.

### 3. Forward reading with A/B isolated Source Cards (Step 3)
Every paper, dataset, or document gets a two-column card written strictly in order:
- **Column A — What it does itself**: written from the original source *without looking at the outline* (research question, data and method, conclusion, what it argues against, and what was actually read: full text / pages / abstract).
- **Column B — What it can do for this piece**: which purpose row it serves, how, and what it *cannot* do. Every claim in B must rest on A.

Any source whose Column A does not support a purpose in the table gets no place in the outline. The check script rejects citations to sources marked as having no use.

### 4. Physical separation of audit ledger and readable outline (Step 4)
Strict traceability requires IDs, version tracking, and per-point checks, yet putting codes inside an outline ruins readability. This workflow splits them into two sibling files:
- **Working file (`Purpose_Workfile_<piece>_<YYYY-MM-DD>.md`)**: the full audit ledger holding all IDs (`M/F/P/S`), version statuses, round-by-round confirmation logs, source cards, per-point deletion tests, check results, handoffs, and correction logs.
- **Outline file (`Outline_<piece>_<YYYY-MM-DD>.md`)**: a clean standalone document readable on its own. Each part opens with its purpose, each paragraph heading states `### 第 N 段：<paragraph purpose>`, each point is a complete sentence carrying its logical link to the point before, and an annotated bibliography at the end states what each source does itself and what it does in this piece. The check script forbids any internal row IDs or codes from leaking into the outline.

Every point must also pass the **Deletion Test**: if this point is removed, does the paragraph's purpose fail? If not, delete it.

### 5. Three-layer anti-shortcut verification (Step 5)
- **5a. Deterministic Python script (`scripts/check_workfile.py`)**: zero external dependencies (Python 3 standard library only). Verifies every section and completion record exists, blocks placeholder text ("same as above", "TBD", etc.), checks ID cross-references and counts across the scope list, framework card, purpose table, source cards, and outline, and ensures every round in the purpose log has user confirmation.
- **5b. Fresh-context checker (`references/checker_prompt.md`)**: spawns a brand-new, non-forked subagent with zero prior conversation context, passing only the working file, outline, and source paths. Anything not written in the file counts as not done. It audits eight substantive criteria — including spot-checking source cards against original texts, catching open questions silently treated as settled, and checking that negations in the outline have a stated source.
- **5c. Top-down self-check**: walks through every part, every paragraph, and every point in order (`whole → part → paragraph → point`) to verify both coverage and the deletion test. Any failure sends the work back to the step where the error began.

### 6. Purpose-carrying handoff & root-cause rollback (Steps 6–7)
- **Purpose-carrying handoff**: when delegating drafting to a colleague or another agent, the outline itself carries every paragraph's purpose and every source's original scope; returned drafts are verified per point for both factual accuracy and whether the point still achieves its purpose.
- **Root-cause rollback**: when the user flags an error, the agent never patches only the spot pointed at. It identifies which step the error started in (framework → 1, purpose → 2, source → 3, content → 4, handoff → 6), confirms with the user, redoes everything from that step down, and reruns all three checks.

---

## Workflow at a glance

```text
Step 1  Collect framework ── Scope list (dates & status) → 5-type Framework Card
          ↓
Step 2  Derive purposes ──── Separate Purpose vs. Means → Send full table every round & wait
          ↓
Step 3  Read forward ─────── Column A from original (no peeking at outline) → Column B grounded in A
          ↓
Step 4  Write outline ────── Clean standalone outline + Deletion Test + Annotated bibliography
          ↓
Step 5  Three-layer check ── Python script → Fresh-context subagent → Whole→Point self-check
          ↓
Step 6  Handoff & verify  /  Step 7  Rollback to root-cause step on any correction
```

---

## Repository structure

```text
purpose-first-outline/
├── SKILL.md                      # Complete 7-step workflow, rules, and paragraph drafting guide
├── templates/
│   └── workfile.md               # Purpose working file template (audit ledger)
├── scripts/
│   └── check_workfile.py         # Deterministic Python 3 structure checker (stdlib only)
└── references/
    └── checker_prompt.md         # Audit prompt for the fresh-context subagent
```

---

## Quick start

1. Place this directory in your AI agent's skills folder (e.g., `~/.agents/skills/purpose-first-outline/` or `~/.skills/purpose-first-outline/`).
2. Invoke `/purpose-first-outline` in your agent tool and point it to your unorganized notes, chat records, data, and source files.
3. Run the structure check at Step 5a (or anytime during drafting):

```bash
python3 scripts/check_workfile.py <path-to-working-file>
```

Exit code `0` means all structural checks pass; exit code `1` lists every missing section, placeholder, broken ID, count mismatch, or unconfirmed purpose round.

---

## Who this is for (and who it is not for)

- **For**: Researchers, students, and long-form writers who already have a complete idea scattered across notes, data, and conversations and want to turn it into a tight, source-faithful outline; users running multi-agent writing workflows that need clean, purpose-carrying handoffs.
- **Not for**: Anyone hoping to drop in a broad topic and let AI invent the thesis and generate an essay effortlessly — this workflow refuses to design your argument for you, and it will keep handing the complete Purpose Table back to you every round until you verify every step yourself.
