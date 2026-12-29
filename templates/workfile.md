# Purpose Working File: <piece title & task>

Each step writes only into its own section. At the start of every round, read this file first. Placeholders ("same as above", "done", "see above", "TBD", "TODO", "同上", "已完成", "见前文") are not output.
ID conventions: materials `M1`, `M2`…; framework rows `F1`, `F2`…; purposes `P0` (whole piece), `P1`, `P2`…; source cards `S1`, `S2`… (used only in this working file; outline points are referenced by position, e.g. `Method P3.2`).

## 1a Scope list

Write the version date from the file or the conversation date. Status must be one of: `current`, `superseded by Mx`, `abandoned`. Project records such as coding criteria, data, and results are decisions written down by the user and must be listed. Abandoned materials stay listed and marked, and are not used.

| # | Material | Location | Date | Status | Handled |
|---|---|---|---|---|---|
| M1 | <user message or file in scope> | <conversation or file path> | <YYYY-MM-DD> | <current / superseded by Mx / abandoned> | <done / none> |

Completion (step 1a): <total items in scope; all marked done or none; every item has a date and status>

## 1b Framework card

Type must be one of: `fixed wording`, `decision`, `goal`, `open question`, `correction`. Quote `fixed wording` verbatim; write the rest as one clean sentence in the user's own terms. When two rows disagree on the same matter, the later one holds: append `(superseded by Fx)` to the older row's content. Never turn a rule from a project record into an `open question`. Write `—` in Reason if none. Scope must be `task-only` or `general`.

| # | Type | Content | Reason | Source | Scope |
|---|---|---|---|---|---|
| F1 | <type> | <content> | <reason or —> | <M id> | <task-only / general> |

Completion (step 1b): <every item in 1a has rows here or is marked none; all six columns filled>

## 2 Purpose table

Level must be `whole` or `part`. Exactly one `whole` row (`P0`). **Purpose** states what the whole piece aims to accomplish and how each part serves `P0` directly; name every referenced concept concretely (if mentioning the research question, write it out). The ground a part provides for the next part is simply what its purpose delivers — do not add a separate clause describing the next part's job or restating this part's means. Parts serve `P0` directly, not one another. **Means** states what the reader must know or accept after this part to achieve its purpose; never write means in the Purpose column. Write the previous `P` id in Builds on (`—` for the first part).

| # | Level | Name | Purpose | Means | Builds on | Basis |
|---|---|---|---|---|---|---|
| P0 | whole | <piece title> | <whole-piece purpose> | <how it achieves P0> | — | <F ids> |
| P1 | part | <part name> | <how this part serves P0> | <what the reader must know or accept> | — | <F ids> |

### Purpose table update log

Add one row for every round, including rounds where nothing changed (write `unchanged` and why). A round is each time the user sends a message asking for work on this piece. Send the complete updated Purpose Table every round (with this round's changes marked inside it) and wait for confirmation before continuing, so User confirmation must always be filled. Row 1 is the initial confirmation.

| Round | What this message brought | What changed in the purpose table | User confirmation |
|---|---|---|---|
| R1 | <initial purpose derivation> | <created P0–Pn> | <YYYY-MM-DD; user edits or "unchanged"> |

Completion (step 2): <P0 is not a finding or answer; parts connect in order; every row traces to 1b>

## 3 Source cards

Write Column A strictly from the original without looking at the Purpose Table or any outline draft. Every sentence in Column B must rest on Column A. In `B Role in this piece`, cite `P` ids; if the source cannot support any purpose, write `none` (the card then cannot be cited in the outline).

### S1 <Author Year Title>
- Read: <full text / pages X–Y / abstract only>
- A Question:
- A Data & Method:
- A Conclusion:
- A Argues Against: <write "none" if none>
- B Role in this piece:
- B Cannot do:

Completion (step 3): <total sources in scope; every source has a card with both columns filled>

## 4 Outline

Outline file: <outline filename in the same folder as this working file>

Write the outline as its own standalone file in the user's language so the reader can follow it without opening this working file: one `##` section per part opening with that part's purpose in one sentence; each paragraph headed `### <Paragraph N>: <paragraph purpose>` (in the user's language, e.g. `### Paragraph 1: ...`, `### 第 1 段：...`, `### Paragraphe 1 : ...`); points in order as complete sentences carrying their logical link to the point before and citing sources as `Author (Year)`; at the end an annotated bibliography (`## Annotated bibliography` or localized equivalent) giving what each source does itself (from Column A) and what it does in this piece. No internal IDs or codes anywhere in the outline.

Check every point below using language-neutral position `<Part> P<para>.<point>` (e.g. `Method P3.2`). Cite `S` or `F` ids in Basis. In Deletion test, state whether the paragraph's purpose fails if this point is removed, and why it stays.

| Position | What it completes for the paragraph | Basis | Deletion test |
|---|---|---|---|
| <Part P1.1> | <job for paragraph purpose> | <S/F ids> | <if removed..., keep> |

Completion (step 4): <outline file written; total points; every row filled and passed deletion test>

## 5 Checks

### 5a Structure script
Result: <last line of check_workfile.py output>

### 5b Fresh-context checker

| Item | Result | Reason |
|---|---|---|
| <check item> | <pass / fail> | <reason with positions or IDs> |

### 5c Self-check (one row per part, per paragraph `<Part> P<n>`, and per point `<Part> P<n>.<m>`: parts check coverage; paragraphs check coverage and whether the part fails without them; points check deletion test and latest project records)

| Position | Result | Reason |
|---|---|---|
| <Part> | <pass / fail> | <reason> |
| <Part P1> | <pass / fail> | <reason> |
| <Part P1.1> | <pass / fail> | <reason> |

Completion (step 5): <all three checks complete; zero fail items remaining>

## 6 Handoff

<If no separate executor, write "No handoff for this task." Otherwise record: recipient, exact brief, and per-point checks on accuracy and purpose fulfillment after return.>

Completion (step 6): <no handoff / handed off and verified>

## 7 Correction log

| # | User's correction | Step where error began | Step redone from | What changed |
|---|---|---|---|---|
