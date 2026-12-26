#!/usr/bin/env python3
"""Structure check for a purpose-first-outline working file.

Catches skipped steps: missing sections or completion records, empty cells,
placeholders, unfilled template text, broken ids and mismatched counts.
It does not judge content; the fresh-context checker does that.

Usage: python3 check_workfile.py <working file>
Exit code 0 = pass, 1 = fail.
"""
import re
import sys

SECTIONS = ["1a", "1b", "2", "3", "4", "5", "6", "7"]
NEED_COMPLETION = ["1a", "1b", "2", "3", "4", "5", "6"]
PLACEHOLDERS = ["同上", "已完成", "见前文", "见上文", "见上", "参见前", "TBD", "TODO", "……", "..."]
DASH_OK = {"理由", "前提来自", "与上一点的关系"}
TYPES = {"定稿表述", "已定决定", "目标", "待决问题", "纠正"}
CARD_FIELDS = ["读了什么", "A 问题", "A 数据与方法", "A 结论", "A 反驳什么",
               "B 能替本文做什么", "B 不能做什么"]

errors = []


MEANS_PREFIXES = ("读者要接受", "读者要知道", "读者读完", "让读者接受", "读者必须接受")

def err(msg):
    errors.append(msg)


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
        if lines[i].strip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s\-|:]+\|\s*$", lines[i + 1]):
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


def check_cell(sec, row_id, col, val):
    if val == "":
        err(f"[{sec}] {row_id}：“{col}”是空的")
        return
    if "<" in val and ">" in val:
        err(f"[{sec}] {row_id}：“{col}”还是模板文字：{val}")
    if val in {"—", "-", "–"} and col not in DASH_OK:
        err(f"[{sec}] {row_id}：“{col}”不能只写“—”")
    for p in PLACEHOLDERS:
        if p in val:
            err(f"[{sec}] {row_id}：“{col}”含占位“{p}”，要写出内容")


def check_rows(sec, rows, id_col):
    for r in rows:
        rid = r.get(id_col, "?") or "?"
        for col, val in r.items():
            check_cell(sec, rid, col, val)


def ids_in(val, prefix):
    return set(re.findall(rf"\b{prefix}\d+\b", val))


def completion(sec, lines):
    for line in lines:
        if line.startswith("完成记录"):
            body = re.split(r"[：:]", line, maxsplit=1)
            content = body[1].strip() if len(body) > 1 else ""
            if not content or ("<" in content and ">" in content):
                err(f"[{sec}] 完成记录没有填写")
            return
    err(f"[{sec}] 缺少完成记录")


def main(path):
    text = open(path, encoding="utf-8").read()
    secs = split_sections(text)
    for s in SECTIONS:
        if s not in secs:
            err(f"缺少第 {s} 节")
    for s in NEED_COMPLETION:
        if s in secs:
            completion(s, secs[s])

    # 1a scope list
    m_ids = set()
    if "1a" in secs:
        t = parse_tables(secs["1a"])
        rows = t[0][1] if t else []
        if not rows:
            err("[1a] 范围清单没有任何一行")
        check_rows("1a", rows, "#")
        for r in rows:
            m_ids.add(r.get("#", ""))
            if r.get("处理情况") not in {"已处理", "无内容"}:
                err(f"[1a] {r.get('#')}：处理情况只能是“已处理”或“无内容”")
            if "日期" not in r or "状态" not in r:
                err(f"[1a] {r.get('#')}：缺少“日期”或“状态”栏")
            else:
                st = r.get("状态", "")
                if not (st in {"现行", "已放弃"} or re.fullmatch(r"被 ?M\d+ ?取代", st)):
                    err(f"[1a] {r.get('#')}：状态只能是“现行”“已放弃”或“被 Mx 取代”")
        for r in rows:
            m = re.fullmatch(r"被 ?(M\d+) ?取代", r.get("状态", ""))
            if m and m.group(1) not in m_ids:
                err(f"[1a] {r.get('#')}：取代它的 {m.group(1)} 不在范围清单里")

    # 1b framework card
    f_ids = set()
    decided_f = set()
    if "1b" in secs:
        t = parse_tables(secs["1b"])
        rows = t[0][1] if t else []
        if not rows:
            err("[1b] 框架卡没有任何一行")
        check_rows("1b", rows, "#")
        cited_m = set()
        for r in rows:
            f_ids.add(r.get("#", ""))
            if r.get("类型") == "已定决定" and "不排" in r.get("内容", ""):
                decided_f.add(r.get("#", ""))
            if r.get("类型") not in TYPES:
                err(f"[1b] {r.get('#')}：类型“{r.get('类型')}”不在五类之内")
            if r.get("适用范围") not in {"本任务", "通用"}:
                err(f"[1b] {r.get('#')}：适用范围只能是“本任务”或“通用”")
            src = ids_in(r.get("出处", ""), "M")
            if not src:
                err(f"[1b] {r.get('#')}：出处没有写 M 编号")
            for m in src - m_ids:
                err(f"[1b] {r.get('#')}：出处 {m} 不在范围清单里")
            cited_m |= src
        if "1a" in secs:
            t1a = parse_tables(secs["1a"])
            for r in (t1a[0][1] if t1a else []):
                if r.get("处理情况") == "已处理" and r.get("#") not in cited_m:
                    err(f"[1b] 范围清单的 {r.get('#')} 标了已处理，但框架卡里没有出自它的行")

    # 2 purpose table
    p_ids = set()
    if "2" in secs:
        t = parse_tables(secs["2"])
        rows = t[0][1] if t else []
        check_rows("2", rows, "#")
        if t and "达成方式" not in t[0][0]:
            err("[2] 目的表缺少“达成方式”一栏：目的和达成方式要分开写")
        for r in rows:
            if r.get("目的", "").startswith(MEANS_PREFIXES):
                err(f"[2] {r.get('#')}：目的一栏写的是读者要接受或知道什么，这是达成方式，不是目的")
        whole = [r for r in rows if r.get("层级") == "全文"]
        if len(whole) != 1:
            err(f"[2] 全文目的必须正好一行，现在有 {len(whole)} 行")
        if not [r for r in rows if r.get("层级") == "部分"]:
            err("[2] 没有任何部分的目的")
        for r in rows:
            p_ids.add(r.get("#", ""))
            if r.get("层级") not in {"全文", "部分"}:
                err(f"[2] {r.get('#')}：层级只能是“全文”或“部分”")
            basis = ids_in(r.get("依据", ""), "F")
            if not basis:
                err(f"[2] {r.get('#')}：依据没有写 F 编号")
            for f in basis - f_ids:
                err(f"[2] {r.get('#')}：依据 {f} 不在框架卡里")
        for r in rows:
            for p in ids_in(r.get("前提来自", ""), "P") - p_ids:
                err(f"[2] {r.get('#')}：前提来自 {p}，目的表里没有这一行")
        log = [tb for tb in t if "轮次" in tb[0]]
        if not log or not log[0][1]:
            err("[2] 缺少目的表更新记录（每一轮都要写一行）")
        else:
            for r in log[0][1]:
                rid = r.get("轮次", "?") or "?"
                changed = r.get("目的表改了什么", "")
                for col in ["轮次", "本轮消息带来了什么", "目的表改了什么"]:
                    check_cell("2 更新记录", rid, col, r.get(col, ""))
                conf = r.get("用户确认", "")
                if not conf or conf in {"—", "-", "–"} or ("<" in conf and ">" in conf):
                    err(f"[2 更新记录] {rid}：这一轮的完整目的表还没有得到用户确认，不能继续")
                else:
                    check_cell("2 更新记录", rid, "用户确认", conf)

    # 3 source cards
    s_ids, s_nojob = set(), set()
    if "3" in secs:
        cards, cur = {}, None
        for line in secs["3"]:
            m = re.match(r"^###\s+(S\d+)\b(.*)", line)
            if m:
                cur = m.group(1)
                cards[cur] = {"_title": m.group(2).strip()}
                continue
            if cur:
                m2 = re.match(r"^-\s*(.+?)[：:](.*)$", line)
                if m2:
                    cards[cur][m2.group(1).strip()] = m2.group(2).strip()
        for sid, c in cards.items():
            s_ids.add(sid)
            if not c["_title"] or ("<" in c["_title"] and ">" in c["_title"]):
                err(f"[3] {sid}：没有写文献名")
            for fld in CARD_FIELDS:
                v = c.get(fld, "")
                if fld not in c:
                    err(f"[3] {sid}：缺少“{fld}”")
                else:
                    check_cell("3", sid, fld, v)
            job = c.get("B 能替本文做什么", "")
            if job.strip() == "无":
                s_nojob.add(sid)
            else:
                ps = ids_in(job, "P")
                if not ps:
                    err(f"[3] {sid}：“B 能替本文做什么”没有写服务哪个 P 编号（没用就写“无”）")
                for p in ps - p_ids:
                    err(f"[3] {sid}：B 栏写的 {p} 不在目的表里")

    # 4 outline: its own file, checked here; section 4 holds per-point checks by position
    import os
    k_ids = []
    unit_ids = []  # parts and paragraphs, for the 5c self-check
    if "4" in secs:
        lines4 = secs["4"]
        fl = [l for l in lines4 if l.startswith("大纲文件")]
        oname = re.split(r"[：:]", fl[0], maxsplit=1)[-1].strip() if fl else ""
        opath = os.path.join(os.path.dirname(os.path.abspath(path)), oname) if oname else ""
        if not oname or "<" in oname:
            err("[4] 没有写大纲文件名（“大纲文件：…”）")
        elif not os.path.exists(opath):
            err(f"[4] 大纲文件 {oname} 不存在")
        else:
            otext = open(opath, encoding="utf-8").read()
            bib_m = re.search(r"^##\s+(Annotated bibliography|文献)", otext, re.M | re.I)
            if not bib_m:
                err("[4] 大纲文件末尾没有 annotated bibliography（“## Annotated bibliography”）")
            body = otext[:bib_m.start()] if bib_m else otext
            bib = otext[bib_m.start():] if bib_m else ""
            for code in sorted(set(re.findall(r"(?<![A-Za-z])[KPFSMLRIC]\d{1,3}(?![\d.])", otext))):
                err(f"[4] 大纲文件里出现代号 {code}：大纲要能单独读，不用代号")
            names = set(re.findall(r"([A-Z][A-Za-zÀ-ÿ'’\-]+)[^（()\n。；]{0,60}?[（(](\d{4})", body))
            names |= set(re.findall(r"[（(]([A-Z][A-Za-zÀ-ÿ'’\-]+)[^（()\n]{0,60}?\s(\d{4})", body))
            for nm, yr in sorted(names):
                if nm not in bib:
                    err(f"[4] 大纲引用了 {nm}（{yr}），文献表里没有")
            prow = parse_tables(secs.get("2", []))[0][1] if parse_tables(secs.get("2", [])) else []
            deferred = {r.get("名称") for r in prow
                        if ("暂不排" in r.get("达成方式", "") or "暂时不排" in r.get("达成方式", ""))
                        and ids_in(r.get("依据", ""), "F") & decided_f}
            part, para, pts, heads = None, 0, {}, {}
            olines = body.splitlines()
            for i, line in enumerate(olines):
                m = re.match(r"^##\s+(.+)$", line)
                if m and not line.startswith("###"):
                    part, para = m.group(1).strip(), 0
                    heads[part] = 0
                    nxt = next((l for l in olines[i + 1:] if l.strip()), "")
                    if not nxt or nxt.startswith("#") or nxt.startswith("---"):
                        err(f"[4] 大纲的“{part}”开头没有写这部分的目的")
                    continue
                m = re.match(r"^###\s+(.+)$", line)
                if m and part:
                    para += 1
                    mm = re.match(r"^第\s*\d+\s*段[：:]\s*(.+)$", m.group(1).strip())
                    if not mm:
                        err(f"[4] {part} 第{para}段：标题要写成“第 N 段：<段目的>”")
                    elif mm.group(1).startswith(MEANS_PREFIXES):
                        err(f"[4] {part} 第{para}段：段目的写的是读者要接受或知道什么，这是达成方式，不是目的")
                    pts[(part, para)] = 0
                    unit_ids.append(f"{part.split()[0]} 第{para}段")
                    continue
                if line.startswith("- ") and part and para:
                    pts[(part, para)] += 1
                    heads[part] += 1
                    k_ids.append(f"{part.split()[0]} 第{para}段第{pts[(part, para)]}点")
            for h in heads:
                if heads[h]:
                    unit_ids.insert(0, h.split()[0])
            for (pt, pa), n in pts.items():
                if n == 0:
                    err(f"[4] {pt} 第{pa}段没有任何一点")
            for r in prow:
                nm = r.get("名称", "")
                if r.get("#") == "P0" or not nm:
                    continue
                hit = [h for h in heads if h.startswith(nm) or nm.startswith(h)]
                if (not hit or not any(heads[h] for h in hit)) and nm not in deferred:
                    err(f"[4] 目的表里的 {r.get('#')}（{nm}）在大纲里没有任何一点")
        t = parse_tables(lines4)
        rows = t[0][1] if t else []
        if not rows:
            err("[4] 没有逐点核对表")
        check_rows("4", rows, "位置")
        got = [re.sub(r"\s+", "", r.get("位置", "")) for r in rows]
        want = [re.sub(r"\s+", "", k) for k in k_ids]
        for k in want:
            if k not in got:
                err(f"[4] 大纲的 {k} 没有核对行")
        for g in got:
            if want and g not in want:
                err(f"[4] 核对行 {g} 在大纲里找不到")
        for r in rows:
            kid = r.get("位置", "")
            basis = r.get("依据", "")
            ss, fs = ids_in(basis, "S"), ids_in(basis, "F")
            if not ss and not fs:
                err(f"[4] {kid}：依据没有写 S 或 F 编号")
            for s_ in ss - s_ids:
                err(f"[4] {kid}：引用了 {s_}，但第 3 节没有这张文献卡")
            for s_ in ss & s_nojob:
                err(f"[4] {kid}：引用了 {s_}，可它的卡写着对本文“无”用处")
            for f in fs - f_ids:
                err(f"[4] {kid}：依据 {f} 不在框架卡里")

    # 5 checks
    if "5" in secs:
        lines = secs["5"]
        res = [l for l in lines if l.startswith("结果")]
        if not res or not re.split(r"[：:]", res[0], maxsplit=1)[-1].strip() or "<" in res[0]:
            err("[5a] 没有记录结构脚本的结果")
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
                err(f"[5] 缺少 {name}")
                continue
            t = parse_tables(sub[name])
            rows = t[0][1] if t else []
            if not rows:
                err(f"[{name}] 没有任何核对行")
            idc = "项" if name == "5b" else "位置"
            check_rows(name, rows, idc)
            for r in rows:
                if r.get("结果") not in {"过", "不过"}:
                    err(f"[{name}] {r.get(idc)}：结果只能是“过”或“不过”")
                elif r.get("结果") == "不过":
                    err(f"[{name}] {r.get(idc)}：还是“不过”，要回到出错的那一步改完重核")
            if name == "5c":
                got = {re.sub(r"\s+", "", r.get("位置", "")) for r in rows}
                want = {re.sub(r"\s+", "", k) for k in k_ids + unit_ids}
                for k in want - got:
                    err(f"[5c] 大纲的 {k} 没有自查行（每部分、每段、每点各一行）")
                for k in got - want:
                    err(f"[5c] 自查里的 {k} 不在大纲里")

    # 6 handoff
    if "6" in secs:
        body = "\n".join(l for l in secs["6"] if not l.startswith("完成记录")).strip()
        if not body or ("<" in body and ">" in body):
            err("[6] 交接这一节没有内容（没有执行者就写“本任务无交接”）")

    # 7 corrections
    if "7" in secs:
        t = parse_tables(secs["7"])
        if t:
            check_rows("7", t[0][1], "#")

    if errors:
        print(f"不通过：{len(errors)} 处问题")
        for e in errors:
            print(" - " + e)
        return 1
    print(f"通过：各节齐全，{len(k_ids)} 个点、{len(s_ids)} 张文献卡、{len(f_ids)} 条框架卡，编号和数量都对得上")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
