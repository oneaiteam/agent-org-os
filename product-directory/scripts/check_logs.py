#!/usr/bin/env python3
"""检查交接日志、决策日志和每日日志是否符合 templates/ 里的格式。

用法：
    python3 scripts/check_logs.py <项目目录> [<项目目录> ...]

检查的文件（相对于项目目录）：
    docs/handoff.md        交接日志
    memory/decisions.md    决策日志
    logs/YYYY-MM-DD.md     每日日志（logs/ 下的每个 .md 文件）

检查内容：
    - 必填字段：交接每条要有「做了什么 / 做到哪 / 下一步 / 卡在哪」，且不为空；
      决策表要有规定的列，每格不为空；每日日志要有规定的小节和表格。
    - 时间格式：YYYY-MM-DD HH:MM，并写明时区。
    - 只追加：交接和决策按出现顺序，时间不能倒退（同一时间允许）。
    - 每日日志：文件名是日期，标题里的日期要和文件名一致。
    - 交接标题里的「谁」要和下一行【谁】一致。
    - 模板占位：日期还是字面的 YYYY-MM-DD 的记录或行视为模板占位，跳过并给提示，不算错误。
    - 语言：中文模板和 en/templates/ 里的英文模板都支持。字段名、小节名、表头可以是中文或英文，
      例如「做了什么」或「What was done」，「每日日志」或「Daily log」。来源标记「【谁】」两种语言一样。
    - 提示语言：默认中文。加 --lang en（或 --lang=en），或设置环境变量 AGENT_ORG_OS_LANG=en，
      提示和本说明改为英文；--lang 优先于环境变量。--lang 只接受 zh 或 en。
      提示语言和被检查文件的语言无关：中文和英文模板都可以检查。

只用 Python 标准库。全部通过退出码 0，有问题退出码 1，用法错误退出码 2。
"""

import datetime as dt
import os
import re
import sys
from pathlib import Path

# ---------- 提示语言 ----------
# LANG 是提示语言（zh 或 en），由 --lang 或环境变量 AGENT_ORG_OS_LANG 决定，默认 zh。
# 检查逻辑始终输出中文提示，选了 en 时在打印前按下面的对照表翻译成英文。

LANG = "zh"
LANG_ENV = "AGENT_ORG_OS_LANG"


def split_lang(argv):
    """从参数里取出 --lang，返回 (剩余参数, 语言, 错误信息或 None)。"""
    rest, lang, err = [], None, None
    it = iter(argv)
    for a in it:
        if a == "--lang":
            lang = next(it, None)
            if lang is None:
                err = "--lang 后面要写 zh 或 en / --lang needs a value: zh or en"
        elif a.startswith("--lang="):
            lang = a[len("--lang="):]
        else:
            rest.append(a)
    if lang is None and err is None:
        lang = os.environ.get(LANG_ENV) or "zh"
    if err is None and lang not in ("zh", "en"):
        err = f"--lang 只支持 zh 或 en，收到：{lang} / --lang only accepts zh or en, got: {lang}"
    return rest, (lang if lang in ("zh", "en") else "zh"), err


# 检查中用到的中文字段名、小节名、表头，在英文提示里换成英文模板的叫法
TERMS_EN = {
    "做了什么": "What was done",
    "做到哪": "Where it stands",
    "下一步": "Next step",
    "卡在哪": "Blocked on",
    "日期": "Date",
    "决定": "Decision",
    "要点": "Details",
    "影响": "Impact",
    "来源": "Source",
    "今天的方向": "Today's direction",
    "各成员进展": "Progress by member",
    "合并与评审": "Merges and reviews",
    "卡住的事": "Blocked items",
    "待负责人决定": "Waiting for owner decision",
    "明天": "Tomorrow",
    "成员": "Member",
    "交付物 / 链接": "Deliverable / link",
    "状态": "Status",
    "决定卡": "Decision card",
    "要决定什么": "What to decide",
    "建议": "Suggestion",
}


def _term(name):
    return TERMS_EN.get(name, name)


# (中文提示的正则, 生成英文提示的函数)。按顺序匹配，第一条匹配的生效。
MSG_EN = [
    (r"^模板占位记录（日期还是 YYYY-MM-DD），未检查；第一条真实记录写好后请删掉或替换它$",
     lambda m: "template placeholder entry (date is still YYYY-MM-DD), not checked; delete or replace it once the first real entry is written"),
    (r"^交接标题没有写明时区，应写成「## YYYY-MM-DD HH:MM（UTC\+9） · 谁 · 关联」$",
     lambda m: 'handoff heading has no time zone; write it as "## YYYY-MM-DD HH:MM (UTC+9) · who · related"'),
    (r"^交接标题格式不对，应写成「## YYYY-MM-DD HH:MM（时区） · 谁 · 关联 Issue/PR」$",
     lambda m: 'handoff heading has the wrong format; write it as "## YYYY-MM-DD HH:MM (time zone) · who · related Issue/PR"'),
    (r"^日期或时间不存在：「(.+)」$",
     lambda m: f'date or time does not exist: "{m[1]}"'),
    (r"^交接日志里没有任何记录（每条记录以「## 」开头）$",
     lambda m: 'the handoff log has no entries (each entry starts with "## ")'),
    (r"^标题下一行应写来源标记「【(.+)】」$",
     lambda m: f'the line after the heading should be the source tag "【{m[1]}】"'),
    (r"^来源标记【(.+)】和标题里的「(.+)」不一致$",
     lambda m: f'source tag 【{m[1]}】 does not match "{m[2]}" in the heading'),
    (r"^缺少「- (.+)：」一行$",
     lambda m: f'missing the "- {_term(m[1])}:" line'),
    (r"^「(.+)」是空的，没有内容写「无」$",
     lambda m: f'"{_term(m[1])}" is empty; write "none" if there is nothing to say'),
    (r"^时间倒退：(\S+ \S+) 早于上一条 (\S+ \S+)（第 (\d+) 行）；只追加的日志时间不能倒退$",
     lambda m: f"time goes backwards: {m[1]} is earlier than the previous entry {m[2]} (line {m[3]}); times in an append-only log must not go backwards"),
    (r"^决策日志里没有表格$",
     lambda m: "the decision log has no table"),
    (r"^决策表缺少「(.+)」列$",
     lambda m: f'the decision table is missing the "{_term(m[1])}" column'),
    (r"^决策表里没有任何决定$",
     lambda m: "the decision table has no decisions"),
    (r"^这一行只有 (\d+) 格，表头有 (\d+) 列$",
     lambda m: f"this row has {m[1]} cells, but the header has {m[2]} columns"),
    (r"^「(.+)」是空的$",
     lambda m: f'"{_term(m[1])}" is empty'),
    (r"^模板占位行（日期还是 YYYY-MM-DD），未检查；第一条真实决定写好后请删掉这一行$",
     lambda m: "template placeholder row (date is still YYYY-MM-DD), not checked; delete this row once the first real decision is written"),
    (r"^日期格式不对：「(.+)」，应写成「YYYY-MM-DD HH:MM（时区）」$",
     lambda m: f'wrong date format: "{m[1]}"; write it as "YYYY-MM-DD HH:MM (time zone)"'),
    (r"^没有写明时区：在日期后写「（UTC\+9）」之类，或在表头「日期」列写明时区$",
     lambda m: 'no time zone given: add something like "(UTC+9)" after the date, or state the time zone in the "Date" column header'),
    (r"^日期或时间不存在：(.+)$",
     lambda m: f"date or time does not exist: {m[1]}"),
    (r"^时间倒退：(\S+ \S+) 早于上一行 (\S+ \S+)（第 (\d+) 行）；只追加的日志时间不能倒退$",
     lambda m: f"time goes backwards: {m[1]} is earlier than the previous row {m[2]} (line {m[3]}); times in an append-only log must not go backwards"),
    (r"^每日日志文件名应为 YYYY-MM-DD\.md$",
     lambda m: "daily log file names must be YYYY-MM-DD.md"),
    (r"^文件名里的日期不存在：(.+)$",
     lambda m: f"the date in the file name does not exist: {m[1]}"),
    (r"^文件是空的$",
     lambda m: "the file is empty"),
    (r"^第一行应为「# 每日日志 · YYYY-MM-DD」（英文模板：「# Daily log · YYYY-MM-DD」）$",
     lambda m: 'the first line should be "# Daily log · YYYY-MM-DD" (Chinese template: "# 每日日志 · YYYY-MM-DD")'),
    (r"^标题日期 (\S+) 和文件名日期 (\S+) 不一致$",
     lambda m: f"the date in the title ({m[1]}) does not match the date in the file name ({m[2]})"),
    (r"^缺少小节「## (.+)」$",
     lambda m: f'missing section "## {_term(m[1])}"'),
    (r"^小节「(.+)」是空的，没有内容写「无」$",
     lambda m: f'section "{_term(m[1])}" is empty; write "none" if there is nothing to say'),
    (r"^小节「(.+)」里缺少表格$",
     lambda m: f'section "{_term(m[1])}" has no table'),
    (r"^小节「(.+)」的表格缺少「(.+)」列$",
     lambda m: f'the table in section "{_term(m[1])}" is missing the "{_term(m[2])}" column'),
    (r"^不是目录$",
     lambda m: "not a directory"),
    (r"^找不到交接日志$",
     lambda m: "handoff log not found"),
    (r"^找不到决策日志$",
     lambda m: "decision log not found"),
    (r"^找不到每日日志（logs/YYYY-MM-DD\.md）$",
     lambda m: "no daily logs found (logs/YYYY-MM-DD.md)"),
]
MSG_EN = [(re.compile(p_), f) for p_, f in MSG_EN]


def tr(msg):
    """把一条中文提示翻成英文；找不到对照时原样返回，并在后面标出来。"""
    if LANG != "en":
        return msg
    for pat, fn in MSG_EN:
        m = pat.match(msg)
        if m:
            return fn(m)
    return msg + " [no English translation]"

DATE = r"\d{4}-\d{2}-\d{2}"
TIME = r"\d{2}:\d{2}"
TZ_INNER = r"(?:UTC|GMT)(?:\s*[+-]\s*\d{1,2}(?::?\d{2})?)?|[+-]\d{2}:?\d{2}|[A-Za-z]{2,5}"
TZ = rf"(?:{TZ_INNER})"

HANDOFF_HEADING = re.compile(
    rf"^##\s+(?P<date>{DATE})\s+(?P<time>{TIME})\s*[（(](?P<tz>{TZ})[)）]\s*·\s*(?P<who>.+?)\s*·\s*(?P<ref>.+?)\s*$"
)
HANDOFF_HEADING_LOOSE = re.compile(
    rf"^##\s+(?P<date>{DATE})\s+(?P<time>{TIME})\s*·\s*(?P<who>.+?)\s*·\s*(?P<ref>.+?)\s*$"
)
SOURCE_TAG = re.compile(r"^【(?P<who>[^】]+)】\s*$")
HANDOFF_FIELDS = ["做了什么", "做到哪", "下一步", "卡在哪"]
HANDOFF_FIELDS_EN = {
    "做了什么": ["What was done", "What I did"],
    "做到哪": ["Where it stands", "Progress", "Current status"],
    "下一步": ["Next step", "Next steps", "Next"],
    "卡在哪": ["Blocked on", "Blockers", "Blocked by"],
}

DECISION_COLUMNS = ["日期", "决定", "要点", "影响", "来源"]
DECISION_COLUMNS_EN = {
    "日期": ["date"],
    "决定": ["decision"],
    "要点": ["details", "key points", "summary"],
    "影响": ["impact", "affects"],
    "来源": ["source"],
}
DECISION_DT = re.compile(rf"^(?P<date>{DATE})(?:\s+(?P<time>{TIME}))?(?:\s*[（(](?P<tz>{TZ})[)）])?\s*$")

DAILY_NAME = re.compile(rf"^(?P<date>{DATE})\.md$")
DAILY_TITLE = re.compile(rf"^#\s*(?:每日日志|Daily log)\s*·\s*(?P<date>{DATE})", re.IGNORECASE)
DAILY_SECTIONS = ["今天的方向", "各成员进展", "合并与评审", "卡住的事", "待负责人决定", "明天"]
DAILY_TABLES = {
    "各成员进展": ["成员", "做了什么", "交付物 / 链接", "状态"],
    "待负责人决定": ["决定卡", "要决定什么", "建议"],
}
DAILY_SECTIONS_EN = {
    "今天的方向": ["Today's direction", "Direction for today"],
    "各成员进展": ["Progress by member", "Member progress"],
    "合并与评审": ["Merges and reviews"],
    "卡住的事": ["Blocked items", "Blockers"],
    "待负责人决定": ["Waiting for owner decision", "Pending owner decisions", "Awaiting owner decision"],
    "明天": ["Tomorrow"],
}
DAILY_TABLE_COLS_EN = {
    "成员": ["Member"],
    "做了什么": ["What was done", "What they did"],
    "交付物 / 链接": ["Deliverable / link", "Deliverables / links", "Deliverable/link"],
    "状态": ["Status"],
    "决定卡": ["Decision card"],
    "要决定什么": ["What to decide", "Decision needed"],
    "建议": ["Suggestion", "Recommendation"],
}


def _norm(text):
    return " ".join(text.replace("’", "'").split()).casefold()


def section_key(name):
    """把每日日志的小节名（中文或英文）统一成中文名；认不出就原样返回。"""
    n = _norm(name)
    for zh, ens in DAILY_SECTIONS_EN.items():
        if n == _norm(zh) or n in {_norm(e) for e in ens}:
            return zh
    return name.strip()


def header_has(header, col):
    names = {_norm(col)} | {_norm(e) for e in DAILY_TABLE_COLS_EN.get(col, [])}
    return any(_norm(h) in names for h in header)


def field_pattern(field):
    names = [field] + HANDOFF_FIELDS_EN.get(field, [])
    alt = "|".join(re.escape(n).replace("\\ ", "\\s+") for n in names)
    return re.compile(rf"^\s*-\s*(?:{alt})\s*[：:]\s*(?P<val>.*)$", re.IGNORECASE)


PLACEHOLDER = "YYYY-MM-DD"


class Report:
    def __init__(self):
        self.errors = []
        self.notes = []
        self.files = 0

    def error(self, path, line, msg):
        where = f"{path}:{line}" if line else str(path)
        self.errors.append(f"{where}: {tr(msg)}")

    def note(self, path, line, msg):
        where = f"{path}:{line}" if line else str(path)
        self.notes.append(f"{where}: {tr(msg)}")


def parse_when(date_s, time_s):
    try:
        d = dt.datetime.strptime(date_s, "%Y-%m-%d")
    except ValueError:
        return None
    if time_s:
        try:
            t = dt.datetime.strptime(time_s, "%H:%M")
        except ValueError:
            return None
        d = d.replace(hour=t.hour, minute=t.minute)
    return d


def split_row(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]


def is_separator(cells):
    return all(re.fullmatch(r":?-{3,}:?", c) for c in cells if c != "") and any(cells)


def strip_code_blocks(lines):
    """把代码块里的行换成空行，避免把格式示例当成记录。"""
    out, in_code = [], False
    for line in lines:
        if line.lstrip().startswith("```"):
            in_code = not in_code
            out.append("")
            continue
        out.append("" if in_code else line)
    return out


def check_handoff(path, rep):
    rep.files += 1
    lines = strip_code_blocks(path.read_text(encoding="utf-8").splitlines())
    entries = []
    for i, line in enumerate(lines, 1):
        if not line.startswith("## "):
            continue
        m = HANDOFF_HEADING.match(line)
        if not m and line[3:].lstrip().startswith(PLACEHOLDER):
            # 模板里的占位示例，还没换成真实记录：跳过，只提示
            rep.note(path, i, "模板占位记录（日期还是 YYYY-MM-DD），未检查；第一条真实记录写好后请删掉或替换它")
            entries.append({"start": i, "when": None, "who": None, "placeholder": True})
            continue
        if not m:
            if HANDOFF_HEADING_LOOSE.match(line):
                rep.error(path, i, "交接标题没有写明时区，应写成「## YYYY-MM-DD HH:MM（UTC+9） · 谁 · 关联」")
            else:
                rep.error(path, i, "交接标题格式不对，应写成「## YYYY-MM-DD HH:MM（时区） · 谁 · 关联 Issue/PR」")
            entries.append({"start": i, "when": None, "who": None, "placeholder": False})
            continue
        when = parse_when(m["date"], m["time"])
        if when is None:
            rep.error(path, i, f"日期或时间不存在：{m['date']} {m['time']}")
        entries.append({"start": i, "when": when, "who": m["who"].strip(), "placeholder": False})

    if not entries:
        rep.error(path, 0, "交接日志里没有任何记录（每条记录以「## 」开头）")
        return

    for idx, e in enumerate(entries):
        if e["placeholder"]:
            continue
        end = entries[idx + 1]["start"] - 1 if idx + 1 < len(entries) else len(lines)
        body = lines[e["start"]:end]
        body_no = list(range(e["start"] + 1, end + 1))

        if e["who"] is not None:
            tag = None
            for ln, text in zip(body_no, body):
                if text.strip():
                    tag = (ln, SOURCE_TAG.match(text.strip()))
                    break
            if tag is None or tag[1] is None:
                rep.error(path, e["start"], f"标题下一行应写来源标记「【{e['who']}】」")
            elif tag[1]["who"].strip() != e["who"]:
                rep.error(path, tag[0], f"来源标记【{tag[1]['who'].strip()}】和标题里的「{e['who']}」不一致")

        for field in HANDOFF_FIELDS:
            pat = field_pattern(field)
            found = [(ln, pat.match(t)) for ln, t in zip(body_no, body) if pat.match(t)]
            if not found:
                rep.error(path, e["start"], f"缺少「- {field}：」一行")
            elif not found[0][1]["val"].strip():
                rep.error(path, found[0][0], f"「{field}」是空的，没有内容写「无」")

    prev = None
    for e in entries:
        if e["when"] is None:
            continue
        if prev is not None and e["when"] < prev[0]:
            rep.error(path, e["start"], f"时间倒退：{e['when']:%Y-%m-%d %H:%M} 早于上一条 {prev[0]:%Y-%m-%d %H:%M}（第 {prev[1]} 行）；只追加的日志时间不能倒退")
        prev = (e["when"], e["start"])


def find_tables(lines):
    tables, cur = [], []
    for i, line in enumerate(lines, 1):
        if line.strip().startswith("|"):
            cur.append((i, split_row(line)))
        else:
            if cur:
                tables.append(cur)
            cur = []
    if cur:
        tables.append(cur)
    return tables


def check_decisions(path, rep):
    rep.files += 1
    lines = strip_code_blocks(path.read_text(encoding="utf-8").splitlines())
    tables = find_tables(lines)
    if not tables:
        rep.error(path, 0, "决策日志里没有表格")
        return
    table = tables[0]
    header_line, header = table[0]
    cols = {}
    for name in DECISION_COLUMNS:
        ens = DECISION_COLUMNS_EN.get(name, [])
        hits = [k for k, c in enumerate(header) if c.startswith(name) or any(c.casefold().startswith(e) for e in ens)]
        if not hits:
            rep.error(path, header_line, f"决策表缺少「{name}」列")
        else:
            cols[name] = hits[0]
    if "日期" not in cols:
        return
    header_tz = re.search(rf"[（(](?P<tz>{TZ})[)）]", header[cols["日期"]])

    rows = table[1:]
    if rows and is_separator(rows[0][1]):
        rows = rows[1:]
    if not rows:
        rep.error(path, header_line, "决策表里没有任何决定")
        return

    prev = None
    for ln, cells in rows:
        if is_separator(cells):
            continue
        if len(cells) < len(header):
            rep.error(path, ln, f"这一行只有 {len(cells)} 格，表头有 {len(header)} 列")
            continue
        for name, k in cols.items():
            if not cells[k]:
                rep.error(path, ln, f"「{name}」是空的")
        date_cell = cells[cols["日期"]]
        if not date_cell:
            continue
        if date_cell.startswith(PLACEHOLDER):
            rep.note(path, ln, "模板占位行（日期还是 YYYY-MM-DD），未检查；第一条真实决定写好后请删掉这一行")
            continue
        m = DECISION_DT.match(date_cell)
        if not m:
            rep.error(path, ln, f"日期格式不对：「{date_cell}」，应写成「YYYY-MM-DD HH:MM（时区）」")
            continue
        if not m["tz"] and not header_tz:
            rep.error(path, ln, "没有写明时区：在日期后写「（UTC+9）」之类，或在表头「日期」列写明时区")
        when = parse_when(m["date"], m["time"])
        if when is None:
            rep.error(path, ln, f"日期或时间不存在：「{date_cell}」")
            continue
        if prev is not None and when < prev[0]:
            rep.error(path, ln, f"时间倒退：{when:%Y-%m-%d %H:%M} 早于上一行 {prev[0]:%Y-%m-%d %H:%M}（第 {prev[1]} 行）；只追加的日志时间不能倒退")
        prev = (when, ln)


def check_daily(path, rep):
    rep.files += 1
    lines = strip_code_blocks(path.read_text(encoding="utf-8").splitlines())
    name_m = DAILY_NAME.match(path.name)
    if not name_m:
        rep.error(path, 0, "每日日志文件名应为 YYYY-MM-DD.md")
    elif parse_when(name_m["date"], None) is None:
        rep.error(path, 0, f"文件名里的日期不存在：{name_m['date']}")

    first = next(((i, t) for i, t in enumerate(lines, 1) if t.strip()), None)
    if first is None:
        rep.error(path, 0, "文件是空的")
        return
    title_m = DAILY_TITLE.match(first[1].strip())
    if not title_m:
        rep.error(path, first[0], "第一行应为「# 每日日志 · YYYY-MM-DD」（英文模板：「# Daily log · YYYY-MM-DD」）")
    elif name_m and title_m["date"] != name_m["date"]:
        rep.error(path, first[0], f"标题日期 {title_m['date']} 和文件名日期 {name_m['date']} 不一致")

    sections = {}
    order = []
    for i, line in enumerate(lines, 1):
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            sections[section_key(m[1])] = i
            order.append((section_key(m[1]), i))
    for sec in DAILY_SECTIONS:
        if sec not in sections:
            rep.error(path, 0, f"缺少小节「## {sec}」")

    # 小节内容不能为空
    for k, (name, start) in enumerate(order):
        end = order[k + 1][1] - 1 if k + 1 < len(order) else len(lines)
        if name in DAILY_SECTIONS and not any(t.strip() for t in lines[start:end]):
            rep.error(path, start, f"小节「{name}」是空的，没有内容写「无」")

    # 表格列
    for sec, cols in DAILY_TABLES.items():
        if sec not in sections:
            continue
        start = sections[sec]
        later = [i for _, i in order if i > start]
        end = min(later) - 1 if later else len(lines)
        tables = find_tables(lines[start:end])
        if not tables:
            rep.error(path, start, f"小节「{sec}」里缺少表格")
            continue
        header = tables[0][0][1]
        for c in cols:
            if not header_has(header, c):
                rep.error(path, start + tables[0][0][0], f"小节「{sec}」的表格缺少「{c}」列")


def check_project(root, rep):
    root = Path(root)
    if not root.is_dir():
        rep.error(root, 0, "不是目录")
        return
    handoff = root / "docs" / "handoff.md"
    decisions = root / "memory" / "decisions.md"
    logs = root / "logs"
    if handoff.is_file():
        check_handoff(handoff, rep)
    else:
        rep.error(handoff, 0, "找不到交接日志")
    if decisions.is_file():
        check_decisions(decisions, rep)
    else:
        rep.error(decisions, 0, "找不到决策日志")
    daily = sorted(p for p in logs.glob("*.md")) if logs.is_dir() else []
    if not daily:
        rep.error(logs, 0, "找不到每日日志（logs/YYYY-MM-DD.md）")
    for p in daily:
        check_daily(p, rep)


DOC_EN = """Check that the handoff log, decision log, and daily logs follow the format in templates/.

Usage:
    python3 scripts/check_logs.py [--lang zh|en] <project-dir> [<project-dir> ...]

Files checked (relative to the project directory):
    docs/handoff.md        handoff log
    memory/decisions.md    decision log
    logs/YYYY-MM-DD.md     daily logs (every .md file in logs/)

What is checked:
    - Required fields: each handoff entry needs "What was done / Where it stands / Next step /
      Blocked on", none of them empty; the decision table needs the required columns, with no empty
      cells; daily logs need the required sections and tables.
    - Time format: YYYY-MM-DD HH:MM, with the time zone stated.
    - Append-only: in the handoff and decision logs, times must not go backwards in the order the
      entries appear (the same time is allowed).
    - Daily logs: the file name is a date, and the date in the title must match the file name.
    - The "who" in a handoff heading must match the 【who】 on the next line.
    - Template placeholders: entries or rows whose date is still the literal YYYY-MM-DD are treated
      as placeholders; they are skipped with a note and do not count as errors.
    - Language of the files: both the Chinese templates and the English templates in en/templates/
      are supported. Field names, section names, and table headers may be Chinese or English, for
      example "做了什么" or "What was done", "每日日志" or "Daily log". The source tag "【who】" is
      the same in both languages.
    - Message language: Chinese by default. Add --lang en (or --lang=en), or set the environment
      variable AGENT_ORG_OS_LANG=en, to get English messages and this help; --lang takes precedence
      over the environment variable. --lang only accepts zh or en. The message language is
      independent of the language of the files being checked.

Uses only the Python standard library. Exit code 0 if everything passes, 1 if there are problems,
2 for usage errors.
"""


def main(argv):
    global LANG
    argv, LANG, err = split_lang(argv)
    en = LANG == "en"
    if err:
        print(err, file=sys.stderr)
        return 2
    if not argv or argv[0] in ("-h", "--help"):
        print(DOC_EN.strip() if en else __doc__.strip())
        return 0 if argv else 2
    rep = Report()
    for root in argv:
        check_project(root, rep)
    for n in rep.notes:
        print(f"[note] {n}" if en else f"[提示] {n}")
    if rep.errors:
        rep.errors.sort(key=lambda e: (e.split(":", 1)[0], int(m.group(1)) if (m := re.match(r"[^:]+:(\d+):", e)) else 0))
        for e in rep.errors:
            print(f"[error] {e}" if en else f"[错误] {e}")
        if en:
            n_err = len(rep.errors)
            print(f"\nCheck failed: {rep.files} file{'s' if rep.files != 1 else ''}, {n_err} problem{'s' if n_err != 1 else ''}.")
        else:
            print(f"\n检查未通过：{rep.files} 个文件，{len(rep.errors)} 个问题。")
        return 1
    if en:
        extra = f", {len(rep.notes)} note{'s' if len(rep.notes) != 1 else ''}" if rep.notes else ""
        print(f"Check passed: {rep.files} file{'s' if rep.files != 1 else ''}, 0 problems{extra}.")
    else:
        extra = f"，{len(rep.notes)} 条提示" if rep.notes else ""
        print(f"检查通过：{rep.files} 个文件，0 个问题{extra}。")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
