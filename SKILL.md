---
name: purpose-first-outline
description: Workflow for making, revising or checking an outline or plan of sections and paragraphs for a written piece (paper, chapter, report, presentation) in any language, for purpose-first review of an outline, for handing an outline to another writer or agent, and for drafting prose from an outline. It derives the purpose from the user's framework and has the user confirm it before any content, reads every source forward before giving it a job, makes every point justify itself against its paragraph's purpose, and sends corrections back to the step where the error began. Each step writes its own section into a working file; a script and a fresh-context checker catch skipped steps.
---

# Purpose-first outline

## The failure this workflow fixes

My direction of work is reversed: I build from what is at hand toward a purpose, instead of from the purpose toward the content. It shows up in three places, and the same reversal causes all three.

1. **At the start, the purpose is taken, not derived.** I grab whatever is nearest: the literal wording of the request, the answer to the research question, a constraint from the previous task, or my own paraphrase of the research question. I do not derive the purpose from the user's framework (their research question, what this kind of piece is for, where the reader has to be brought), and I do not confirm it, so everything built afterwards drifts further.
2. **During the work, content is chosen because it exists, not because it does a job.** A point goes in because it is in the materials, true, or on topic, not because it completes something for the level above. Sources get a claim assigned before they are read, and I then look in the original for the half-sentence that fits: selective truth that looks fine and falls apart at the first question.
3. **At handoff, the outline carries content but no purposes.** Without each point's job and without what each source itself does, the executor can only take the fixed claim into the original and hunt for matching words, and expand labels mechanically.

Two habits make this worse. When corrected, I patch only the spot pointed at instead of re-checking from the purpose down. And I skip a step when I judge that an earlier step already covered it; that judgement is invisible and nobody checks it.

## Rules that hold in every step

- **Language.** Conduct all user communication, every round's Purpose Table, all working-file cell contents, and the entire standalone Outline in the user's language (any language). Keep the working file's structural headers, status tags, and enum keywords in the standard English schema from `templates/workfile.md` so `scripts/check_workfile.py` validates them cleanly (the script also accepts legacy Chinese headers and keywords for backward compatibility).
- **Working file.** Copy `templates/workfile.md` into the project, next to the piece, as `Purpose_Workfile_<piece>_<YYYY-MM-DD>.md`. Every step writes only into its own section. At the start of every round, and always after the context has been summarised, read the working file first, then update the purpose table (step 2); never continue from memory.
- **No step is covered by another.** Every step writes its own section and its own completion record. Placeholders ("same as above", "done", "see above", "TBD", "TODO", 「同上」「已完成」「见前文」) are not output. If a step's content overlaps an earlier one, write it out again and still run this step's checks, recording each result.
- **Each step opens by reading the previous completion record** in the file. If it is missing or incomplete, go back and finish that step before moving on.
- **Task list.** Put one item per step in the app's task list and tick a step only when its completion record is written.
- **The user's terms.** Write with the user's own concepts and vocabulary, never coined abstractions of mine.
- **The user decides design.** This workflow organises and checks the user's piece; it does not add research targets, sections or arguments of mine.

## The workflow

### Step 1 — Collect the user's framework (sections 1a, 1b)

1a **Scope list.** List every material in scope before reading: each of the user's messages for this task, the outline and progress files in the project, the project's own records of what was decided during the work (coding criteria, data, results files), and what earlier sessions on this task settled (from their records, not from memory). Give each material its date (the version date written in the file, or the date of the conversation) and its status: `current`, `superseded by Mx` (a later material says something different about the same matter), or `abandoned` (the user dropped it, even if its files are still in the folder). A project record such as the coding criteria is the user's decision written down: its rules count as decided whether or not the conversation that produced them can still be found. An abandoned material stays on the list, marked, and is not used. Done when the list exists and every item has a date and a status.

1b **Framework card.** Go through the scope list item by item, in order. Sort every substantive part into one of five types and record it:

| Type | What it is | How to record it |
|---|---|---|
| `fixed wording` | wording already written for use (the research question as written in the outline, a settled definition in the coding criteria) | quote verbatim; the wording is the decision |
| `decision` | something decided in discussion (e.g. descriptive exploratory study, no hypotheses) | one clean sentence of mine, in the user's terms |
| `goal` | something the user wants achieved | one sentence of mine; the user's reasons go in the Reason column, and they never become tasks |
| `open question` | still being thought about, asked or compared | record as an open question; never treat it as decided |
| `correction` | the user's correction of me | record as a constraint |

Every row also records its source (which `M` id) and its scope (`task-only` or `general`). A row I cannot type with confidence goes to `open question`; do not guess for the user. Recording scope is what stops a previous task's constraint from leaking into this one. When two rows say different things about the same matter, the later one holds: end the older row's content with `(superseded by Fx)`, and nothing in sections 2–4 rests on it. A rule found in a project record is a `decision` or `fixed wording`: never turn it into an `open question` and never ask the user about it again. Rows from a material marked `abandoned` are not written at all.

Done when every item of 1a has rows in 1b or is marked `none`, and every row has all columns filled.

### Step 2 — Derive the purposes, then stop for the user (section 2)

Write the purpose of the whole piece (`whole`, `P0`), then of each part (`part`, `P1`–`Pn`). For each row write two things, in two separate columns:

- **Purpose**: what the whole piece aims to accomplish, and how each part serves the whole-piece purpose directly. The parts do not serve each other (a later part does not exist to serve an earlier one, nor an earlier one to complete a later one); each serves the top objective directly, and lays the ground the next part stands on. Example: in an exploratory research paper, the Introduction's purpose is to make the reader think the research question is worth asking; the Literature review's purpose is to show that the question has not been answered and to supply the concepts needed to answer it.
- **Means**: what the reader must accept or know after this part. This is how the part achieves its purpose, not the purpose. "The reader must accept three things" is a means.

Each row cites the framework rows (`F` ids) it is derived from, and the part before it (`P` id) whose output it stands on.

Checks:
- The whole-piece purpose is not a finding and not the answer to the research question. For an exploratory research paper, findings are evidence, and the discussion weighs how far that evidence answers the question.
- Each part's purpose says how it serves the whole-piece purpose. Whatever the purpose names, it names concretely: if it says "the research question", it writes the research question out.
- The basis a part provides for the following part is what its own purpose delivers (the Introduction delivers the research question, which the Literature review then shows to be unanswered). Do not add a separate clause for it. A clause that describes the next part's work, or restates this part's means, is wrong.
- A purpose that only lists what the reader must accept or know is a means written in the purpose column: rewrite it.
- Purpose and means are in separate columns, and every part has both.
- Every purpose traces to a row of 1b.

**Gate.** Send the user, in plain words in the user's language, the purpose table together with every refined sentence and every open question from 1b. Do not start step 3 until the user confirms. Log the confirmation in the update log.

**Every round updates the purpose table.** A round is each time the user sends a message asking for work on this piece: a correction, a revision, the next part, a check. At the start of every round, before touching anything else, read the purpose table from the file and update it with what this message brings: new decisions, corrections, a changed understanding of what a part is for. Log every round in the update log, including rounds where nothing changed (write `unchanged` and why).

Then, in every round, send the user the **whole current purpose table**: the complete new version, with this round's changes marked inside it, not a list of the changed rows. Wait for confirmation before doing anything else. Do this in every round, changed or not. The reason: reported a few rows at a time, small changes pile up until the table is far from where it started, and the user would have to scroll all the way back and piece the current version together. A full version every round keeps the whole purpose in front of the user, so drift is caught the round it happens.

There is one working file and one purpose table per piece. Moving from the outline to drafting prose is the same piece and continues the same table. A different piece, or a change to the research question, starts a new working file.

### Step 3 — Read the materials forward (section 3)

One card per source (literature, data, post, survey). Two columns, written in this order:

- **A, what it does itself**, written from the original without looking at the Purpose Table or any outline draft: its question, its data and method, its conclusion, and what it explicitly argues against. Note what was read (full text / pages / abstract only).
- **B, what it can do for this piece**: which purpose row (`P` id) it serves and how, and what it cannot do. Every sentence in B must rest on something in A.

A source whose A does not support any purpose gets `none` in `B Role in this piece` and has no place in the outline, however well its half-sentence would fit.

Done when every source in scope has a card with both columns filled.

### Step 4 — Write the outline against the purposes (outline file; checks in section 4)

The outline is its own file, next to the working file (`Outline_<piece>_<YYYY-MM-DD>.md`), written in the user's language so the user can read it without opening anything else: one `##` section per part, opening with that part's purpose in a sentence; each paragraph headed `### <Paragraph N>: <its purpose>` in the user's language (for example `### Paragraph 1: ...`, `### 第 1 段：...`, `### Paragraphe 1 : ...`), a paragraph's purpose being how it serves its part's purpose; under it the points in order, each a full sentence that carries its relation to the point before (because / so / but) and cites its sources as `Author (Year)`; at the end an annotated bibliography (`## Annotated bibliography` or localized equivalent) giving, for each source, what it does itself (from column A) and what it does in this piece. No internal row ids or codes anywhere in it.

Section 4 of the working file names the outline file and records, for each point by its language-neutral position (`<Part> P<para>.<point>`, e.g. `Method P3.2`), what it completes for the paragraph's purpose, its basis (`S` or `F` id), and the deletion test.

**Deletion test:** if this point is removed, does the paragraph's purpose fail? If not, delete the point. Expand a label (five levels, eight tactics) only when the expansion itself serves the purpose. A negation stays only if the negated claim is stated in the piece or its sources.

Done when the outline file exists in this form and every point has its row in section 4 and has passed the deletion test.

### Step 5 — Check from the top down (section 5)

Three checks, in this order, all recorded in section 5:

1. **Structure script.** Run `python3 <skill-dir>/scripts/check_workfile.py <working file>`. It checks that every section and completion record exists, every table cell is filled, there are no placeholders, the counts match (sources cited in the outline have usable cards; the check table has one row per outline point) and every cited row id exists. It must pass. It cannot judge content. One exception it allows: a part the user decided to leave unplanned for now needs no points, provided its Means cell says `deferred` (or `暂不排` / `暂时不排`) and its basis cites a `decision` row whose content records that decision.
2. **Fresh-context checker.** Start a new general-purpose subagent (not a fork) and give it only the working file path, the paths of the sources the cards cite, and the prompt in `references/checker_prompt.md`. Because it has none of my working context, anything not written in the file counts as not done. Copy its per-item verdicts (`pass` / `fail`) into section 5.
3. **My own pass, whole → part → paragraph → point**, reading the purpose table and the outline file, one row each in 5c for every part (`<Part>`), every paragraph (`<Part> P<n>`) and every point (`<Part> P<n>.<m>`). For a part: do its paragraphs together achieve the part's purpose? For a paragraph: do its points together achieve the paragraph's purpose, and would the part's purpose fail without it? For a point: the deletion test, and, when the point states a rule or a number, a check against the latest version of the record it comes from (the coding criteria, the results file), not against an earlier draft or my memory. Record `pass` / `fail` and the reason.

Anything that fails goes back to the step it came from (purpose → step 2, source → step 3, content → step 4). Fix it there, redo the steps below it, and rerun all three checks until everything passes.

### Step 6 — Hand off to an executor, if there is one (section 6)

Write the brief as one colleague handing work to another: the situation, who the piece is for, what it is for, and why this person is asked. No list of dos and don'ts. Attach the outline file (its paragraph headings carry the purposes, its bibliography what each source does), and ask the executor to write every point so that it achieves its job, reading the sources from the beginning. Mention only what they cannot see for themselves, such as deliberate blanks.

When the text comes back, check two things per point: accuracy against the sources and data, and whether the point still does its job. Record both in section 6.

### Step 7 — When the user corrects me (section 7)

1. Decide where the error began: framework misread → step 1; purpose → step 2; source → step 3; content → step 4; handoff → step 6.
2. Tell the user which step, which part, and what the change will mean, and wait for agreement.
3. Redo from that step down, rerun step 5 (whenever steps 1–4 are changed), and log the correction in section 7.

Never patch only the spot pointed at.

## After the outline: drafting prose

Write one paragraph at a time. Before writing, copy the paragraph's purpose from the outline file. After writing, check that the paragraph achieves that purpose and that every sentence serves it. If it does not, rewrite before moving on. For bilingual drafts, write the target language first, then translate the finished text sentence by sentence into the other language, adding nothing that the first version lacks.
