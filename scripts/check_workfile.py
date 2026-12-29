#!/usr/bin/env python3
"""Structure check for a purpose-first-outline working file (multilingual).

Catches skipped steps: missing sections or completion records, empty cells,
placeholders, unfilled template text, broken IDs, leaked internal codes,
unconfirmed purpose rounds, and mismatched counts.
It does not judge content; the fresh-context checker does that.

Supports the standard English working-file schema as well as legacy Chinese
headers/keywords, and validates outlines written in any language.

Usage: python3 check_workfile.py <working file>
Exit code 0 = pass, 1 = fail, 2 = usage error.
"""
import os
import re
import sys

SECTIONS = ["1a", "1b", "2", "3", "4", "5", "6", "7"]
NEED_COMPLETION = ["1a", "1b", "2", "3", "4", "5", "6"]

PLACEHOLDERS_EXACT_OR_SUB = [
    "同上", "已完成", "见前文", "见上文", "见上", "参见前",
    "same as above", "see above", "as above", "tbd", "todo",
    "……", "...",
]

DASH_COLS = {
    "reason", "理由",
    "builds on", "前提来自",
    "relation to previous", "与上一点的关系",
}

HANDLED_OK = {"done", "none", "已处理", "无内容"}
HANDLED_DONE = {"done", "已处理"}

STATUS_FIXED = {"current", "abandoned", "现行", "已放弃"}

TYPES = {
    "fixed wording", "decision", "goal", "open question", "correction",
    "定稿表述", "已定决定", "目标", "待决问题", "纠正",
}
DECISION_TYPES = {"decision", "已定决定"}
SCOPES = {"task-only", "general", "本任务", "通用"}
LEVELS = {"whole", "part", "全文", "部分"}
LEVEL_WHOLE = {"whole", "全文"}
LEVEL_PART = {"part", "部分"}
NO_JOB = {"none", "无"}
VERDICT_PASS = {"pass", "过"}
VERDICT_FAIL = {"fail", "不过"}
VERDICTS = VERDICT_PASS | VERDICT_FAIL

DEFERRED_MARKERS = ("deferred", "暂不排", "暂时不排")
DECISION_DEFER_MARKERS = ("defer", "unplanned", "leave out", "not plan", "不排", "暂不")

MEANS_PREFIXES = (
    "读者要接受", "读者要知道", "读者读完", "让读者接受", "读者必须接受",
    "the reader must accept", "the reader must know",
    "the reader needs to accept", "the reader needs to know",
    "readers must accept", "readers must know",
    "readers need to accept", "readers need to know",
)

CARD_FIELD_GROUPS = [
    ("Read", ("read", "读了什么")),
    ("A Question", ("a question", "a 问题")),
    ("A Data & Method", ("a data & method", "a data and method", "a 数据与方法")),
    ("A Conclusion", ("a conclusion", "a 结论")),
    ("A Argues Against", ("a argues against", "a 反驳什么")),
    ("B Role in this piece", ("b role in this piece", "b 能替本文做什么")),
    ("B Cannot do", ("b cannot do", "b 不能做什么")),
]

BIB_HEADING_RE = re.compile(
    r"^##\s+(?:Annotated bibliography|Bibliography|References|Literature|Sources|"
    r"Bibliographie|Literatur|Referencias|Bibliografia|"
    r"文献|参考文献|参考书目|引用文献|参考文献一覧|참고문헌)\b",
    re.M | re.I,
)
BIB_COMMENT_RE = re.compile(r"<!--\s*bibliography\s*-->", re.I)

NON_AUTHOR_WORDS = {
    "in", "since", "by", "from", "between", "until", "after", "before",
    "during", "around", "about", "circa", "year", "years", "spring",
    "summer", "fall", "autumn", "winter", "january", "february", "march",
    "april", "may", "june", "july", "august", "september", "october",
    "november", "december", "figure", "fig", "table", "section", "chapter",
    "step", "part", "round", "version", "draft", "case", "example",
    "appendix", "note", "notes", "box", "panel", "see", "cf", "e.g", "i.e",
}

errors = []
zh_mode = False


def msg(en, zh):
    return zh if zh_mode else en


def err(en, zh=None):
    errors.append(zh if (zh_mode and zh) else en)


def split_sections(text):
    secs, cur = {}, None
    for line in text.splitlines():
        m = re.match(r"^##\s+(\S+)", line)
        if m:
            cur = m.group(1)
            secs[cur] = []
            continue
        if cur is not None:
            secs[cur].append(line)
    return secs


def parse_tables(lines):
    """Return list of tables; each table = (header list, list of row dicts)."""
    tables, i = [], 0
    while i < len(lines):
        if (
            lines[i].strip().startswith("|")
            and i + 1 < len(lines)
            and re.match(r"^\s*\|[\s\-|:]+\|\s*$", lines[i + 1])
        ):
            header = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            rows, j = [], i + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                cells = [c.strip() for c in lines[j].strip().strip("|").split("|")]
                cells += [""] * (len(header) - len(cells))
                rows.append(dict(zip(header, cells)))
                j += 1
            tables.append((header, rows))
            i = j
        else:
            i += 1
    return tables


def col_val(row, aliases):
    """Return (matched_col_name, value) for the first matching column alias."""
    low_map = {k.strip().lower(): (k, v) for k, v in row.items()}
    for a in aliases:
        hit = low_map.get(a.lower())
        if hit is not None:
            return hit
    return None, ""


def has_col(header, aliases):
    low_h = {h.strip().lower() for h in header}
    return any(a.lower() in low_h for a in aliases)


def is_placeholder(val):
    low = val.lower()
    for p in PLACEHOLDERS_EXACT_OR_SUB:
        if p.isascii() and p.isalpha():
            if re.search(rf"\b{re.escape(p)}\b", low):
                return p
        elif p in low:
            return p
    return None


def check_cell(sec, row_id, col, val):
    if val == "":
        err(f"[{sec}] {row_id}: '{col}' is empty", f"[{sec}] {row_id}：“{col}”是空的")
        return
    if "<" in val and ">" in val:
        err(
            f"[{sec}] {row_id}: '{col}' still contains template placeholder: {val}",
            f"[{sec}] {row_id}：“{col}”还是模板文字：{val}",
        )
    if val in {"—", "-", "–"} and col.strip().lower() not in DASH_COLS:
        err(
            f"[{sec}] {row_id}: '{col}' cannot be just '—'",
            f"[{sec}] {row_id}：“{col}”不能只写“—”",
        )
    p = is_placeholder(val)
    if p:
        err(
            f"[{sec}] {row_id}: '{col}' contains placeholder '{p}'; write the content out",
            f"[{sec}] {row_id}：“{col}”含占位“{p}”，要写出内容",
        )


def check_rows(sec, rows, id_aliases):
    for r in rows:
        _, rid = col_val(r, id_aliases)
        rid = rid or "?"
        for col, val in r.items():
            check_cell(sec, rid, col, val)


def ids_in(val, prefix):
    return set(re.findall(rf"\b{prefix}\d+\b", val))


def completion(sec, lines):
    for line in lines:
        low = line.strip().lower()
        if line.strip().startswith("完成记录") or low.startswith("completion"):
            body = re.split(r"[：:]", line, maxsplit=1)
            content = body[1].strip() if len(body) > 1 else ""
            if not content or ("<" in content and ">" in content):
                err(
                    f"[{sec}] completion record is empty or still template text",
                    f"[{sec}] 完成记录没有填写",
                )
            return
    err(f"[{sec}] missing completion record", f"[{sec}] 缺少完成记录")


def normalize_pos(raw):
    """Normalize a part/paragraph/point position to a canonical key.

    Accepts:
      - 'Method P3.2' or 'Method 第3段第2点' -> ('method', 3, 2)
      - 'Method P3' or 'Method 第3段'        -> ('method', 3, None)
      - 'Method'                             -> ('method', None, None)
    """
    s = raw.strip()
    m = re.match(r"^(.+?)\s+[Pp](\d+)\.(\d+)$", s)
    if m:
        return (re.sub(r"\s+", " ", m.group(1).strip().lower()), int(m.group(2)), int(m.group(3)))
    m = re.match(r"^(.+?)\s*第\s*(\d+)\s*段\s*第\s*(\d+)\s*点$", s)
    if m:
        return (re.sub(r"\s+", " ", m.group(1).strip().lower()), int(m.group(2)), int(m.group(3)))
    m = re.match(r"^(.+?)\s+[Pp](\d+)$", s)
    if m:
        return (re.sub(r"\s+", " ", m.group(1).strip().lower()), int(m.group(2)), None)
    m = re.match(r"^(.+?)\s*第\s*(\d+)\s*段$", s)
    if m:
        return (re.sub(r"\s+", " ", m.group(1).strip().lower()), int(m.group(2)), None)
    return (re.sub(r"\s+", " ", s.lower()), None, None)


def pos_matches(key, valid_keys):
    """Match exact part name OR first-word part prefix for multi-word section titles."""
    if key in valid_keys:
        return True
    part, pa, pt = key
    for vp, vpa, vpt in valid_keys:
        if pa == vpa and pt == vpt and (vp.startswith(part) or part.startswith(vp)):
            return True
    return False


def format_pos(key):
    part, pa, pt = key
    if pa is None:
        return part
    if pt is None:
        return f"{part} P{pa}"
    return f"{part} P{pa}.{pt}"


def extract_citations(body):
    """Extract (author_token, year) citations in Latin and CJK/Unicode scripts."""
    found = set()
    # Latin: Author (2024) or Author et al. (2024) or (Author, 2024)
    for m in re.finditer(
        r"\b([A-Z][A-Za-zÀ-ÿ'’\-]{1,})(?:\s+(?:et\s+al\.|&\s+[A-Z][A-Za-zÀ-ÿ'’\-]+|and\s+[A-Z][A-Za-zÀ-ÿ'’\-]+))?\s*[（(](\d{4}[a-z]?)[）)]",
        body,
    ):
        nm, yr = m.group(1), m.group(2)
        if nm.lower() not in NON_AUTHOR_WORDS:
            found.add((nm, yr))
    for m in re.finditer(
        r"[（(]([A-Z][A-Za-zÀ-ÿ'’\-]{1,})(?:\s+(?:et\s+al\.|&\s+[A-Z][A-Za-zÀ-ÿ'’\-]+|and\s+[A-Z][A-Za-zÀ-ÿ'’\-]+))?,?\s+(\d{4}[a-z]?)[）)]",
        body,
    ):
        nm, yr = m.group(1), m.group(2)
        if nm.lower() not in NON_AUTHOR_WORDS:
            found.add((nm, yr))
    # CJK / Hangul: 张三（2024）, 山田等 (2023), 김철수 (2021)
    for m in re.finditer(
        r"([\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]{2,4}?)(?:等人|等|ら)?\s*[（(](\d{4}[a-z]?)[）)]",
        body,
    ):
        nm, yr = m.group(1), m.group(2)
        # Skip common non-author words right before a parenthetical year
        if nm not in {"例如", "比如", "参见", "截止", "截至", "公元", "大约", "左右", "前后"}:
            found.add((nm, yr))
    return found


def main(path):
    global zh_mode
    text = open(path, encoding="utf-8").read()
    zh_mode = bool(re.search(r"^完成记录|^##\s+1a\s+范围清单", text, re.M))

    secs = split_sections(text)
    for s in SECTIONS:
        if s not in secs:
            err(f"Missing section {s}", f"缺少第 {s} 节")
    for s in NEED_COMPLETION:
        if s in secs:
            completion(s, secs[s])

    # 1a scope list
    m_ids = set()
    if "1a" in secs:
        t = parse_tables(secs["1a"])
        rows = t[0][1] if t else []
        if not rows:
            err("[1a] Scope list has no rows", "[1a] 范围清单没有任何一行")
        check_rows("1a", rows, ["#", "id"])
        for r in rows:
            _, mid = col_val(r, ["#", "id"])
            m_ids.add(mid)
            _, handled = col_val(r, ["Handled", "处理情况"])
            if handled.strip().lower() not in HANDLED_OK:
                err(
                    f"[1a] {mid}: Handled must be 'done' or 'none' (got '{handled}')",
                    f"[1a] {mid}：处理情况只能是“已处理”或“无内容”",
                )
            d_col, _ = col_val(r, ["Date", "日期"])
            s_col, st = col_val(r, ["Status", "状态"])
            if d_col is None or s_col is None:
                err(
                    f"[1a] {mid}: missing 'Date' or 'Status' column",
                    f"[1a] {mid}：缺少“日期”或“状态”栏",
                )
            else:
                st_low = st.strip().lower()
                is_sup_en = re.fullmatch(r"superseded\s+by\s+m\d+", st_low)
                is_sup_zh = re.fullmatch(r"被 ?M\d+ ?取代", st.strip())
                if not (st_low in STATUS_FIXED or is_sup_en or is_sup_zh):
                    err(
                        f"[1a] {mid}: Status must be 'current', 'abandoned', or 'superseded by Mx' (got '{st}')",
                        f"[1a] {mid}：状态只能是“现行”“已放弃”或“被 Mx 取代”",
                    )
        for r in rows:
            _, mid = col_val(r, ["#", "id"])
            _, st = col_val(r, ["Status", "状态"])
            m = re.fullmatch(r"(?:superseded\s+by\s+|被 ?)(M\d+)(?: ?取代)?", st.strip(), re.I)
            if m and m.group(1).upper() not in {x.upper() for x in m_ids}:
                err(
                    f"[1a] {mid}: replacing id {m.group(1)} is not in the scope list",
                    f"[1a] {mid}：取代它的 {m.group(1)} 不在范围清单里",
                )

    # 1b framework card
    f_ids = set()
    decided_f = set()
    if "1b" in secs:
        t = parse_tables(secs["1b"])
        rows = t[0][1] if t else []
        if not rows:
            err("[1b] Framework card has no rows", "[1b] 框架卡没有任何一行")
        check_rows("1b", rows, ["#", "id"])
        cited_m = set()
        for r in rows:
            _, fid = col_val(r, ["#", "id"])
            f_ids.add(fid)
            _, rtype = col_val(r, ["Type", "类型"])
            _, content = col_val(r, ["Content", "内容"])
            _, scope = col_val(r, ["Scope", "适用范围"])
            _, source = col_val(r, ["Source", "出处"])

            if rtype.strip().lower() in DECISION_TYPES and any(
                k in content.lower() for k in DECISION_DEFER_MARKERS
            ):
                decided_f.add(fid)
            if rtype.strip().lower() not in TYPES:
                err(
                    f"[1b] {fid}: Type '{rtype}' is not one of the five allowed types",
                    f"[1b] {fid}：类型“{rtype}”不在五类之内",
                )
            if scope.strip().lower() not in SCOPES:
                err(
                    f"[1b] {fid}: Scope must be 'task-only' or 'general' (got '{scope}')",
                    f"[1b] {fid}：适用范围只能是“本任务”或“通用”",
                )
            src = ids_in(source, "M")
            if not src:
                err(
                    f"[1b] {fid}: Source must cite an M id",
                    f"[1b] {fid}：出处没有写 M 编号",
                )
            for m in src - m_ids:
                err(
                    f"[1b] {fid}: Source {m} is not in the scope list",
                    f"[1b] {fid}：出处 {m} 不在范围清单里",
                )
            cited_m |= src
        if "1a" in secs:
            t1a = parse_tables(secs["1a"])
            for r in (t1a[0][1] if t1a else []):
                _, mid = col_val(r, ["#", "id"])
                _, handled = col_val(r, ["Handled", "处理情况"])
                if handled.strip().lower() in HANDLED_DONE and mid not in cited_m:
                    err(
                        f"[1b] Scope item {mid} is marked done, but no framework row cites it",
                        f"[1b] 范围清单的 {mid} 标了已处理，但框架卡里没有出自它的行",
                    )

    # 2 purpose table
    p_ids = set()
    purpose_rows = []
    if "2" in secs:
        t = parse_tables(secs["2"])
        rows = t[0][1] if t else []
        purpose_rows = rows
        check_rows("2", rows, ["#", "id"])
        if t and not has_col(t[0][0], ["Means", "达成方式"]):
            err(
                "[2] Purpose table is missing a 'Means' column: Purpose and Means must be separate",
                "[2] 目的表缺少“达成方式”一栏：目的和达成方式要分开写",
            )
        for r in rows:
            _, pid = col_val(r, ["#", "id"])
            _, purp = col_val(r, ["Purpose", "目的"])
            if purp.strip().lower().startswith(MEANS_PREFIXES):
                err(
                    f"[2] {pid}: Purpose column states what the reader must know/accept; that belongs in Means",
                    f"[2] {pid}：目的一栏写的是读者要接受或知道什么，这是达成方式，不是目的",
                )
        whole = [r for r in rows if col_val(r, ["Level", "层级"])[1].strip().lower() in LEVEL_WHOLE]
        if len(whole) != 1:
            err(
                f"[2] There must be exactly 1 whole-piece purpose row, found {len(whole)}",
                f"[2] 全文目的必须正好一行，现在有 {len(whole)} 行",
            )
        if not [r for r in rows if col_val(r, ["Level", "层级"])[1].strip().lower() in LEVEL_PART]:
            err("[2] No part-level purpose rows found", "[2] 没有任何部分的目的")
        for r in rows:
            _, pid = col_val(r, ["#", "id"])
            _, lvl = col_val(r, ["Level", "层级"])
            _, basis_val = col_val(r, ["Basis", "依据"])
            p_ids.add(pid)
            if lvl.strip().lower() not in LEVELS:
                err(
                    f"[2] {pid}: Level must be 'whole' or 'part' (got '{lvl}')",
                    f"[2] {pid}：层级只能是“全文”或“部分”",
                )
            basis = ids_in(basis_val, "F")
            if not basis:
                err(
                    f"[2] {pid}: Basis must cite an F id",
                    f"[2] {pid}：依据没有写 F 编号",
                )
            for f in basis - f_ids:
                err(
                    f"[2] {pid}: Basis {f} is not in the framework card",
                    f"[2] {pid}：依据 {f} 不在框架卡里",
                )
        for r in rows:
            _, pid = col_val(r, ["#", "id"])
            _, builds = col_val(r, ["Builds on", "前提来自"])
            for p in ids_in(builds, "P") - p_ids:
                err(
                    f"[2] {pid}: Builds on {p}, which is not in the purpose table",
                    f"[2] {pid}：前提来自 {p}，目的表里没有这一行",
                )
        log = [tb for tb in t if has_col(tb[0], ["Round", "轮次"])]
        if not log or not log[0][1]:
            err(
                "[2] Missing purpose table update log (one row per round)",
                "[2] 缺少目的表更新记录（每一轮都要写一行）",
            )
        else:
            for r in log[0][1]:
                _, rid = col_val(r, ["Round", "轮次"])
                rid = rid or "?"
                for aliases, label in [
                    (["Round", "轮次"], "Round"),
                    (["What this message brought", "本轮消息带来了什么"], "What this message brought"),
                    (["What changed in the purpose table", "目的表改了什么"], "What changed"),
                ]:
                    cname, cval = col_val(r, aliases)
                    check_cell("2 update log", rid, cname or label, cval)
                cname, conf = col_val(r, ["User confirmation", "用户确认"])
                if not conf or conf in {"—", "-", "–"} or ("<" in conf and ">" in conf):
                    err(
                        f"[2 update log] {rid}: full purpose table has not been confirmed by the user yet",
                        f"[2 更新记录] {rid}：这一轮的完整目的表还没有得到用户确认，不能继续",
                    )
                else:
                    check_cell("2 update log", rid, cname or "User confirmation", conf)

    # 3 source cards
    s_ids, s_nojob = set(), set()
    if "3" in secs:
        cards, cur = {}, None
        for line in secs["3"]:
            m = re.match(r"^###\s+(S\d+)\b(.*)", line)
            if m:
                cur = m.group(1)
                cards[cur] = {"_title": m.group(2).strip(), "_fields": {}}
                continue
            if cur:
                m2 = re.match(r"^-\s*(.+?)[：:](.*)$", line)
                if m2:
                    cards[cur]["_fields"][m2.group(1).strip().lower()] = (
                        m2.group(1).strip(),
                        m2.group(2).strip(),
                    )
        for sid, c in cards.items():
            s_ids.add(sid)
            if not c["_title"] or ("<" in c["_title"] and ">" in c["_title"]):
                err(f"[3] {sid}: missing source title", f"[3] {sid}：没有写文献名")
            job_val = ""
            for canon_label, aliases in CARD_FIELD_GROUPS:
                hit = None
                for a in aliases:
                    if a in c["_fields"]:
                        hit = c["_fields"][a]
                        break
                if hit is None:
                    err(
                        f"[3] {sid}: missing field '{canon_label}'",
                        f"[3] {sid}：缺少“{aliases[-1]}”",
                    )
                else:
                    check_cell("3", sid, hit[0], hit[1])
                    if canon_label == "B Role in this piece":
                        job_val = hit[1]
            if job_val:
                if job_val.strip().lower() in NO_JOB:
                    s_nojob.add(sid)
                else:
                    ps = ids_in(job_val, "P")
                    if not ps:
                        err(
                            f"[3] {sid}: 'B Role in this piece' must cite a P id (or write 'none')",
                            f"[3] {sid}：“B 能替本文做什么”没有写服务哪个 P 编号（没用就写“无”）",
                        )
                    for p in ps - p_ids:
                        err(
                            f"[3] {sid}: Column B cites {p}, which is not in the purpose table",
                            f"[3] {sid}：B 栏写的 {p} 不在目的表里",
                        )

    # 4 outline: standalone file checked here; section 4 holds per-point checks
    k_keys = []
    unit_keys = []  # parts and paragraphs for 5c self-check
    if "4" in secs:
        lines4 = secs["4"]
        fl = [
            l for l in lines4
            if l.strip().startswith("大纲文件") or l.strip().lower().startswith("outline file")
        ]
        oname = re.split(r"[：:]", fl[0], maxsplit=1)[-1].strip() if fl else ""
        opath = os.path.join(os.path.dirname(os.path.abspath(path)), oname) if oname else ""
        if not oname or "<" in oname:
            err(
                "[4] Missing outline filename ('Outline file: ...')",
                "[4] 没有写大纲文件名（“大纲文件：…”）",
            )
        elif not os.path.exists(opath):
            err(
                f"[4] Outline file '{oname}' does not exist next to the working file",
                f"[4] 大纲文件 {oname} 不存在",
            )
        else:
            otext = open(opath, encoding="utf-8").read()
            bib_m = BIB_HEADING_RE.search(otext) or BIB_COMMENT_RE.search(otext)
            if not bib_m:
                err(
                    "[4] Outline file is missing an annotated bibliography section ('## Annotated bibliography' or '<!-- bibliography -->')",
                    "[4] 大纲文件末尾没有 annotated bibliography（“## Annotated bibliography”或“## 文献”）",
                )
            body = otext[:bib_m.start()] if bib_m else otext
            bib = otext[bib_m.start():] if bib_m else ""
            for code in sorted(set(re.findall(r"(?<![A-Za-z])[KPFSMLRIC]\d{1,3}(?![\d.])", otext))):
                err(
                    f"[4] Internal code '{code}' leaked into the outline file; the outline must stand alone without codes",
                    f"[4] 大纲文件里出现代号 {code}：大纲要能单独读，不用代号",
                )
            for nm, yr in sorted(extract_citations(body)):
                if nm.lower() not in bib.lower():
                    err(
                        f"[4] Outline cites {nm} ({yr}), which is missing from the bibliography",
                        f"[4] 大纲引用了 {nm}（{yr}），文献表里没有",
                    )
            deferred = set()
            for r in purpose_rows:
                _, rname = col_val(r, ["Name", "名称"])
                _, rmeans = col_val(r, ["Means", "达成方式"])
                _, rbasis = col_val(r, ["Basis", "依据"])
                if any(k in rmeans.lower() for k in DEFERRED_MARKERS) and (
                    ids_in(rbasis, "F") & decided_f
                ):
                    deferred.add(rname.strip().lower())

            part, para, pts, heads = None, 0, {}, {}
            olines = body.splitlines()
            for i, line in enumerate(olines):
                m = re.match(r"^##\s+(.+)$", line)
                if m and not line.startswith("###"):
                    part, para = m.group(1).strip(), 0
                    heads[part] = 0
                    nxt = next((l for l in olines[i + 1:] if l.strip()), "")
                    if not nxt or nxt.startswith("#") or nxt.startswith("---"):
                        err(
                            f"[4] Outline section '{part}' is missing its opening purpose sentence",
                            f"[4] 大纲的“{part}”开头没有写这部分的目的",
                        )
                    continue
                m = re.match(r"^###\s+(.+)$", line)
                if m and part:
                    para += 1
                    heading_txt = m.group(1).strip()
                    mm = re.match(r"^.+?[：:]\s*(.+)$", heading_txt)
                    if not mm:
                        err(
                            f"[4] {part} P{para}: paragraph heading must be '<Paragraph label>: <purpose>'",
                            f"[4] {part} 第{para}段：标题要写成“<段标签>：<段目的>”",
                        )
                    elif mm.group(1).strip().lower().startswith(MEANS_PREFIXES):
                        err(
                            f"[4] {part} P{para}: paragraph heading states reader takeaways (Means), not Purpose",
                            f"[4] {part} 第{para}段：段目的写的是读者要接受或知道什么，这是达成方式，不是目的",
                        )
                    pts[(part, para)] = 0
                    unit_keys.append((part.lower(), para, None))
                    continue
                if line.startswith("- ") and part and para:
                    pts[(part, para)] += 1
                    heads[part] += 1
                    k_keys.append((part.lower(), para, pts[(part, para)]))
            for h in heads:
                if heads[h]:
                    unit_keys.insert(0, (h.lower(), None, None))
            for (pt, pa), n in pts.items():
                if n == 0:
                    err(
                        f"[4] {pt} P{pa} has no points",
                        f"[4] {pt} 第{pa}段没有任何一点",
                    )
            for r in purpose_rows:
                _, pid = col_val(r, ["#", "id"])
                _, nm = col_val(r, ["Name", "名称"])
                if pid == "P0" or not nm:
                    continue
                nm_low = nm.strip().lower()
                hit = [h for h in heads if h.lower().startswith(nm_low) or nm_low.startswith(h.lower())]
                if (not hit or not any(heads[h] for h in hit)) and nm_low not in deferred:
                    err(
                        f"[4] Purpose row {pid} ({nm}) has no points in the outline",
                        f"[4] 目的表里的 {pid}（{nm}）在大纲里没有任何一点",
                    )

        t = parse_tables(lines4)
        rows = t[0][1] if t else []
        if not rows:
            err("[4] Missing per-point check table", "[4] 没有逐点核对表")
        check_rows("4", rows, ["Position", "位置"])
        got_keys = [normalize_pos(col_val(r, ["Position", "位置"])[1]) for r in rows]
        for k in k_keys:
            if not pos_matches(k, got_keys):
                err(
                    f"[4] Outline point '{format_pos(k)}' has no check row in section 4",
                    f"[4] 大纲的 {format_pos(k)} 没有核对行",
                )
        for g in got_keys:
            if k_keys and not pos_matches(g, k_keys):
                err(
                    f"[4] Section 4 check row '{format_pos(g)}' not found in the outline",
                    f"[4] 核对行 {format_pos(g)} 在大纲里找不到",
                )
        for r in rows:
            _, kid = col_val(r, ["Position", "位置"])
            _, basis = col_val(r, ["Basis", "依据"])
            ss, fs = ids_in(basis, "S"), ids_in(basis, "F")
            if not ss and not fs:
                err(
                    f"[4] {kid}: Basis must cite an S or F id",
                    f"[4] {kid}：依据没有写 S 或 F 编号",
                )
            for s_ in ss - s_ids:
                err(
                    f"[4] {kid}: cites {s_}, which has no source card in section 3",
                    f"[4] {kid}：引用了 {s_}，但第 3 节没有这张文献卡",
                )
            for s_ in ss & s_nojob:
                err(
                    f"[4] {kid}: cites {s_}, which is marked as having no use ('none') in section 3",
                    f"[4] {kid}：引用了 {s_}，可它的卡写着对本文“无”用处",
                )
            for f in fs - f_ids:
                err(
                    f"[4] {kid}: cites {f}, which is not in the framework card",
                    f"[4] {kid}：依据 {f} 不在框架卡里",
                )

    # 5 checks
    if "5" in secs:
        lines = secs["5"]
        res = [
            l for l in lines
            if l.strip().startswith("结果") or l.strip().lower().startswith("result")
        ]
        if not res or not re.split(r"[：:]", res[0], maxsplit=1)[-1].strip() or "<" in res[0]:
            err(
                "[5a] Missing structure script result line",
                "[5a] 没有记录结构脚本的结果",
            )
        sub, cur = {}, None
        for line in lines:
            m = re.match(r"^###\s+(5[abc])", line)
            if m:
                cur = m.group(1)
                sub[cur] = []
            elif cur:
                sub[cur].append(line)
        for name in ["5b", "5c"]:
            if name not in sub:
                err(f"[5] Missing subsection {name}", f"[5] 缺少 {name}")
                continue
            t = parse_tables(sub[name])
            rows = t[0][1] if t else []
            if not rows:
                err(f"[{name}] No check rows found", f"[{name}] 没有任何核对行")
            id_aliases = ["Item", "项"] if name == "5b" else ["Position", "位置"]
            check_rows(name, rows, id_aliases)
            for r in rows:
                _, rid = col_val(r, id_aliases)
                _, verdict = col_val(r, ["Result", "结果"])
                vlow = verdict.strip().lower()
                if vlow not in VERDICTS:
                    err(
                        f"[{name}] {rid}: Result must be 'pass' or 'fail' (got '{verdict}')",
                        f"[{name}] {rid}：结果只能是“过”或“不过”",
                    )
                elif vlow in VERDICT_FAIL:
                    err(
                        f"[{name}] {rid}: still marked 'fail'; fix from the originating step and recheck",
                        f"[{name}] {rid}：还是“不过”，要回到出错的那一步改完重核",
                    )
            if name == "5c":
                got_5c = [normalize_pos(col_val(r, ["Position", "位置"])[1]) for r in rows]
                want_5c = k_keys + unit_keys
                for k in want_5c:
                    if not pos_matches(k, got_5c):
                        err(
                            f"[5c] Outline unit '{format_pos(k)}' is missing a self-check row (one per part, paragraph, and point)",
                            f"[5c] 大纲的 {format_pos(k)} 没有自查行（每部分、每段、每点各一行）",
                        )
                for g in got_5c:
                    if want_5c and not pos_matches(g, want_5c):
                        err(
                            f"[5c] Self-check row '{format_pos(g)}' not found in the outline",
                            f"[5c] 自查里的 {format_pos(g)} 不在大纲里",
                        )

    # 6 handoff
    if "6" in secs:
        body = "\n".join(
            l for l in secs["6"]
            if not (l.strip().startswith("完成记录") or l.strip().lower().startswith("completion"))
        ).strip()
        if not body or ("<" in body and ">" in body):
            err(
                "[6] Handoff section is empty (write 'No handoff for this task.' if none)",
                "[6] 交接这一节没有内容（没有执行者就写“本任务无交接”）",
            )

    # 7 corrections
    if "7" in secs:
        t = parse_tables(secs["7"])
        if t:
            check_rows("7", t[0][1], ["#", "id"])

    if errors:
        print(msg(f"FAIL: {len(errors)} issue(s) found", f"不通过：{len(errors)} 处问题"))
        for e in errors:
            print(" - " + e)
        return 1
    print(
        msg(
            f"PASS: all sections complete — {len(k_keys)} point(s), {len(s_ids)} source card(s), {len(f_ids)} framework row(s); IDs and counts match",
            f"通过：各节齐全，{len(k_keys)} 个点、{len(s_ids)} 张文献卡、{len(f_ids)} 条框架卡，编号和数量都对得上",
        )
    )
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
