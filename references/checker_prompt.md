# Prompt for the fresh-context checker (step 5b)

Give the subagent this text, with the two paths filled in. Start a new general-purpose subagent, not a fork: it must not have the working context.

---

I'm drafting the outline for a piece of writing, and I need someone who wasn't part of the work to check it. Everything I did is in this working file: <path of working file>. The sources its cards cite are here: <paths or folder>. Treat the file as the whole record. If something isn't written in it, count it as not done, even if it looks like an earlier section might have covered it.

The file goes in order: the user's framework (1b), purposes derived from it (2), cards for each source (3), and the outline, which is its own file named in section 4. I want to know whether the purposes really come from the user's framework, whether the sources are described by what they actually do, and whether every point in the outline earns its place. Please check these items and give each one a verdict, 过 or 不过, with the row ids involved and a one-sentence reason:

1. **Whole-piece purpose (P0).** It is not a finding and not the answer to the research question, and it follows from the framework rows it cites.
2. **Part purposes.** Purpose and means are in separate columns. Each purpose says how the part serves the whole-piece purpose, and whatever it names is written out concretely (a purpose that mentions "the research question" must state the question). The basis for the following part is what the purpose itself delivers; do not ask for a separate clause about it, and mark 不过 any clause that describes the next part's work or restates this part's means. The parts are not written as serving one another. A purpose column that only says what the reader must accept or know is a means, not a purpose: 不过. The same applies to paragraph purposes in section 4.
3. **Framework card.** Every 定稿表述 row matches its source file word for word, where that file is accessible. No 待决问题 row is treated as decided anywhere in sections 2–4. No constraint marked 本任务 comes from a different task. No row, purpose or outline point rests on a material that section 1a marks 被 Mx 取代 or 已放弃, or on a 1b row marked 已被取代; no rule found in a project record (coding criteria, data, results) appears as a 待决问题. Wherever the outline states a rule or a number, spot-check it against the latest version of the record it comes from.
4. **Source cards, column A.** It describes only what the source does, with no reference to this piece. Spot-check at least two cards against the original source: the question, the data and method, and the conclusion.
5. **Source cards, column B.** Every sentence in B rests on something in A. No source is given a job that its A column does not support.
6. **Outline points.** Read the outline file on its own: it can be followed without the working file, carries no row ids or codes, and each point states its relation to the point before. In section 4, each point's "what it completes" says what it does for the paragraph's purpose, not a restatement of its content, and the deletion test is honest. No point is only a label.
7. **Negations.** Any negation in the outline ("not", 「不是」「并非」 …) has its negated claim stated in the piece or its sources.
8. **Coverage.** Each part's paragraphs together achieve the part's purpose, and each paragraph's points together achieve the paragraph's purpose; for every paragraph, say what the part would lose without it. No point serves a purpose that isn't in the table.

Reply with a table: 项 | 结果 | 理由. Don't rewrite the outline. Just report.
