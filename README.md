# Purpose-First Outline

[中文版](./README.zh-CN.md)

An AI agent skill for turning a complete but unorganized idea into a structured, source-checked outline for a paper, chapter, or report.

## What it helps with, and what it won't do

If your thinking for a paper or report is already complete, you can use this skill even before you have organized a single section. Point the agent at whatever holds your work right now — scattered conversations, rough notes, coding criteria, data, results, or half-abandoned drafts. It sorts out what is still active from what was replaced or dropped, and builds an outline directly from your own framework.

It will not, however, do the thinking for you. Everything in the outline comes from what is actually in your materials and decisions. It does not invent research questions, sections, or arguments, and when something is still unsettled, it records it as an open question instead of guessing. On every round of revision, it sends the full Purpose Table back to you and waits for your confirmation before touching anything else. It takes over the work of organizing your ideas, while making you verify the logic at every turn.

## The problem this skill solves

When asked to plan a long piece of writing, an AI agent usually works backwards: it starts from whatever materials are sitting in front of it and tries to assemble an outline upward, instead of starting from the purpose and deciding what belongs. That habit creates a familiar set of problems:

- **Guessed purposes.** The agent grabs the literal wording of your prompt, a research finding, or a rule from a previous task and treats that as the paper's goal.
- **Cherry-picked sources.** Sources are assigned a point before they are read, and the agent searches the original text for a half-sentence that sounds right.
- **Cluttered outlines.** Points get included because they are in the notes or broadly on topic, even when cutting them would not hurt the argument.
- **Missing context at handoff.** When the outline goes to a writer or another agent without each paragraph's purpose or what each source actually shows, the writer can only expand bullet labels mechanically.
- **Skipped steps and surface patches.** In long sessions, the agent relies on memory, writes "same as above," or patches only the single line you pointed out without fixing the upstream mistake.

This skill flips the direction back and adds mechanical checks so the agent cannot quietly skip steps.

## How it works

The workflow has seven steps. All tracking lives in one working file (`Purpose_Workfile_<piece>_<YYYY-MM-DD>.md`), while the finished outline is written to a separate, clean file (`Outline_<piece>_<YYYY-MM-DD>.md`) with no internal codes or IDs.

1. **Collect the framework.** List every file and message in scope with its date and status (current, superseded, or abandoned). Sort the substantive points into five categories: verbatim settled wording, settled decisions, goals, open questions, and user corrections (scoped as task-only or general so old rules do not leak in).
2. **Derive the purposes, then pause for confirmation.** Write the purpose of the whole piece and of each section. Keep two columns strictly separate: **Purpose** (how this section serves the whole piece) and **Means** (what the reader needs to know or accept by the end of it). The whole-piece purpose cannot be a finding or an answer to the research question. Every time you send a new message, the agent updates the **entire** Purpose Table, marks what changed, and waits for your confirmation before continuing.
3. **Read sources forward.** Make one card per source with two sections written in order:
   - **A. What the source does on its own**, written from the original *without looking at the outline* (its question, data and method, conclusion, what it argues against, and how much was actually read).
   - **B. What it can and cannot do here**, where every sentence must rest on A. Any source whose A does not support a purpose gets cut.
4. **Write the outline and run the deletion test.** Write the outline as a standalone document you can read without opening the working file: each section opens with its purpose, each paragraph heading states the paragraph's purpose, each point is a full sentence linked logically to the one before it, and an annotated bibliography at the end summarizes both what each source does itself and what role it plays here. In the working file, every point must pass a **deletion test**: if removing the point does not break the paragraph's purpose, cut it.
5. **Check in three passes.**
   - **Structure script (`scripts/check_workfile.py`)**: a standard-library Python 3 script that checks for missing sections or completion records, placeholder text ("same as above", "TBD", etc.), broken ID references, mismatched counts between the outline, purpose table, and source cards, unconfirmed purpose rounds, and internal IDs leaking into the outline.
   - **Fresh-context reviewer (`references/checker_prompt.md`)**: a new, non-forked subagent given only the working file, the outline, and the original source paths. Because it has none of the prior conversation, anything not written in the file counts as not done. It audits eight items, including spot-checking source cards against the original texts and checking whether open questions were quietly treated as settled.
   - **Top-down self-check**: a full pass from the whole piece down through each section, paragraph, and point, verifying both coverage and the deletion test.
6. **Hand off with purpose (optional).** When passing the outline to someone else or another agent to draft prose, send the standalone outline as-is so the writer sees each paragraph's goal and each source's actual scope. Check the returned draft point by point for both factual accuracy and whether each point still does its job.
7. **Fix from the root on corrections.** When you point out a mistake, the agent does not patch just that spot. It identifies which step the mistake started in (framework, purpose, source, content, or handoff), confirms with you, redoes everything from that step down, and reruns step 5.

> **Language note:** `SKILL.md` and `references/checker_prompt.md` are written in English, while the working-file template (`templates/workfile.md`) and validation script (`scripts/check_workfile.py`) currently match Chinese section and column headers.

## Repository structure

```text
purpose-first-outline/
├── SKILL.md                      # Full 7-step workflow and paragraph-by-paragraph drafting rules
├── templates/
│   └── workfile.md               # Working-file template (sections 1–7)
├── scripts/
│   └── check_workfile.py         # Python 3 structure checker (stdlib only)
└── references/
    └── checker_prompt.md         # Prompt for the fresh-context review subagent
```

## Usage

1. Copy this folder into your agent's skills directory (for example, `~/.agents/skills/purpose-first-outline/` or `~/.skills/purpose-first-outline/`).
2. Invoke `/purpose-first-outline` and give the agent the paths to your notes, chat records, data, and sources.
3. Run the structure check at step 5a (or at any checkpoint):

```bash
python3 scripts/check_workfile.py <path-to-working-file>
```

The script exits with `0` on pass, or `1` with a list of every structural error it caught.

## When to use it (and when not to)

- **Good fit:** You already have a complete idea for a paper, chapter, or report scattered across notes, chats, and data files, and want a disciplined outline where every point and citation earns its place — or you hand outlines to another writer or agent to draft.
- **Poor fit:** You want to type in a vague topic and let AI invent the argument and write the outline for you. This skill will keep putting the full Purpose Table back in front of you until you confirm every step yourself.
