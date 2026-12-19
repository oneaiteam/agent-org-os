#!/usr/bin/env python3
"""用 git 历史检查交接日志、决策日志和每日日志是否「只追加」。

用法：
    python3 scripts/check_append_only.py [--base <提交>] [--staged] [--lang zh|en] <项目目录> [<项目目录> ...]

检查的文件（相对于项目目录）：
    docs/handoff.md        交接日志：一条记录 = 从「## 」标题行到下一条「## 」之前
    memory/decisions.md    决策日志：一条记录 = 表格里的一行决定
    logs/*.md              每日日志：一份日志在一天里会逐步填写，所以「记录」= 一行；
                           另外，曾经提交过的每日日志文件不能被删除或改名

比较方式：
    - 找出项目目录所在的 git 仓库，按时间顺序取出每个日志文件的所有已提交版本，
      再加上当前版本（默认是工作区文件；加 --staged 则是暂存区里的文件）。
    - 默认逐个比较相邻版本（上一个提交 -> 下一个提交 -> 当前版本），
      所以上一个提交之前的历史也会被检查；--base <提交> 只比较「<提交> 时的版本」和当前版本。
    - 旧版本里已有的记录，必须在新版本里按原顺序原样保留。
      交接和决策日志：旧记录必须是新记录的开头一段，新记录只能加在末尾。
      每日日志：一天之内会在各小节里补内容，所以允许在中间插入新行，但不允许改动或删掉已有的行。
    - 旧记录被修改、删除，或日志文件被删除、改名：报错。

怎么处理空白和模板占位：
    - 空白：比较时忽略每行行尾的空白、文件开头和结尾的空行，以及 Windows 换行（CRLF）。
      行首缩进或行中间的空白变了，算修改。
    - 模板占位：日期还是字面 YYYY-MM-DD 的交接记录或决策行，视为占位，不算记录；
      第一条真实记录写好后删掉或替换占位，不算删除旧记录。
      每日日志模板里的占位行（例如「（今天合并了什么、退回了什么。）」）一旦提交就算已有内容，
      可以在不删掉它的情况下，在它下面或文件末尾追加内容；直接改写或删掉它会被报错。
      如果想直接在占位行上填写，请在提交这份日志之前填好。

没有 git 历史时：
    - 没装 git、项目不在 git 仓库里、仓库还没有任何提交、仓库是浅克隆（历史不全）、
      或 --base 指定的提交不存在：打印原因，跳过检查，退出码 0，不算失败。
    - 日志文件在历史里从未提交过：提示后跳过这个文件。

局限（查不出来的情况）：
    - 旧记录在两次提交之间被改了、后来又改回原样，而中间状态没有提交：比较的是已提交的版本和当前版本，
      看不到中间状态，所以查不出来。
    - git 历史被改写（例如 rebase、amend、force push）后，改写前的版本可能已经不在历史里，
      那时发生过的修改或删除可能漏查。
    - 没有可用的 git 历史，或仓库是浅克隆时，本检查跳过，不会报错；跳过不等于通过。
    - 本检查只看交接、决策日志和每日日志，不看 Issue、PR、角色卡。

提示语言：
    - 默认中文。加 --lang en（或 --lang=en），或设置环境变量 AGENT_ORG_OS_LANG=en，提示和本说明改为英文；
      --lang 优先于环境变量。--lang 只接受 zh 或 en。

只用 Python 标准库和 git 命令。全部通过（或跳过）退出码 0，有问题退出码 1，用法错误退出码 2。
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

# ---------- 提示语言 ----------
# LANG 是提示语言（zh 或 en），由 --lang 或环境变量 AGENT_ORG_OS_LANG 决定，默认 zh。
# 检查逻辑始终生成中文提示，选了 en 时在使用前按下面的对照表翻译成英文。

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


LABEL_EN = {"交接日志": "handoff log", "决策日志": "decision log", "每日日志": "daily log"}
KIND_EN = {
    "删除": "deleted",
    "修改": "modified",
    "删除或修改": "deleted or modified",
    "修改或删除": "modified or deleted",
    "不在末尾追加": "moved, or a new record was inserted before it (new records must be appended at the end)",
}
SKIP_EN = {
    "找不到 git 命令": "git command not found",
    "不在 git 仓库里": "not inside a git repository",
    "git 仓库还没有任何提交": "the git repository has no commits yet",
    "这是浅克隆，git 历史不全（CI 里请用 fetch-depth: 0）": "this is a shallow clone, so the git history is incomplete (use fetch-depth: 0 in CI)",
}
VERSION_EN = {"暂存区": "staging area", "工作区": "working tree"}


def _label(x):
    return LABEL_EN.get(x, x)


def _version(x):
    return VERSION_EN.get(x, x)


# (中文提示的正则, 生成英文提示的函数)。按顺序匹配，第一条匹配的生效。
MSG_EN = [
    (r"^(.+): 在 git 历史里没有提交过，跳过只追加检查$",
     lambda m: f"{m[1]}: never committed in the git history; append-only check skipped for this file"),
    (r"^(.+): (交接日志|决策日志|每日日志)文件被删除（(\S+) 里还有）$",
     lambda m: f"{m[1]}: the {_label(m[2])} file was deleted (it still exists in {_version(m[3])})"),
    (r"^(.+): 不是目录$",
     lambda m: f"{m[1]}: not a directory"),
    (r"^(.+): 路径解析失败$",
     lambda m: f"{m[1]}: could not resolve the path"),
    (r"^(.+): 文件不存在，也没有提交过，跳过$",
     lambda m: f"{m[1]}: file does not exist and was never committed; skipped"),
    (r"^(.*): (找不到 git 命令|不在 git 仓库里|git 仓库还没有任何提交|这是浅克隆，.*|找不到提交 .+)，没有可比的 git 历史，跳过只追加检查$",
     lambda m: f"{m[1]}: {_skip(m[2])}; no git history to compare, append-only check skipped"),
    (r"^(.+): (交接日志|决策日志|每日日志)：(工作区|暂存区|[0-9a-f]{7,40}) -> (工作区|暂存区|[0-9a-f]{7,40})，旧记录被(删除或修改|修改或删除|不在末尾追加|删除|修改)：「(.*?)」"
     r"(?:；旧：「(.*?)」(?:，现在：「(.*)」|(，这一行现在没有了))?|；现在这里是：「(.*)」)?$",
     lambda m: _record_msg(m)),
    (r"^git (.+) 失败：(.*)$",
     lambda m: f"git {m[1]} failed: {m[2]}"),
]


def _skip(reason):
    reason = reason.strip()
    if reason in SKIP_EN:
        return SKIP_EN[reason]
    m = re.match(r"^找不到提交 (.+)$", reason)
    if m:
        return f"commit {m[1]} not found"
    return reason


def _record_msg(m):
    path, label, old_v, new_v, kind, head = m[1], m[2], m[3], m[4], m[5], m[6]
    out = f"{path}: {_label(label)}: {_version(old_v)} -> {_version(new_v)}, old record {KIND_EN.get(kind, kind)}: \"{head}\""
    if m[7] is not None:
        out += f'; old: "{m[7]}"'
        if m[9] is not None:
            out += "; this line is now gone"
        elif m[8] is not None:
            out += f'; now: "{m[8]}"'
    elif m[10] is not None:
        out += f'; now here: "{m[10]}"'
    return out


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

PLACEHOLDER = "YYYY-MM-DD"
DAILY_NAME = re.compile(r"^\d{4}-\d{2}-\d{2}\.md$")


class Skip(Exception):
    """没有可用的 git 历史，跳过检查。"""


def git(repo_dir, *args, check=True, binary=False):
    proc = subprocess.run(
        ["git", "-C", str(repo_dir), *args],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    if check and proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} 失败：{proc.stderr.decode('utf-8', 'replace').strip()}")
    return proc.returncode, proc.stdout if binary else proc.stdout.decode("utf-8", "replace")


def normalize(text):
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return [line.rstrip() for line in text.split("\n")]


def trim_blank_edges(lines):
    start, end = 0, len(lines)
    while start < end and not lines[start].strip():
        start += 1
    while end > start and not lines[end - 1].strip():
        end -= 1
    return lines[start:end]


def strip_code_blocks(numbered):
    """把代码块里的行换成空行，避免把格式示例当成记录（与 check_logs.py 一致）。"""
    out, in_code = [], False
    for no, line in numbered:
        if line.lstrip().startswith("```"):
            in_code = not in_code
            out.append((no, ""))
            continue
        out.append((no, "" if in_code else line))
    return out


def split_row(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]


def is_separator(cells):
    return all(re.fullmatch(r":?-{3,}:?", c) for c in cells if c != "") and any(cells)


def short(text, width=60):
    text = text.strip()
    return text if len(text) <= width else text[: width - 1] + "…"


def first_diff(old_text, new_text):
    """找出两条记录第一处不同的行，返回 (旧行, 新行)。"""
    a, b = old_text.split("\n"), new_text.split("\n")
    for x, y in zip(a, b):
        if x != y:
            return x, y
    if len(a) > len(b):
        return a[len(b)], None
    if len(b) > len(a):
        return None, b[len(a)]
    return old_text, new_text


# ---------- 把文件拆成记录 ----------
# 记录：(所在行号, 规范化后的文本)

def records_handoff(text):
    lines = trim_blank_edges(normalize(text))
    numbered = strip_code_blocks(list(enumerate(lines, 1)))
    starts = [i for i, (_, line) in enumerate(numbered) if line.startswith("## ")]
    records = []
    for k, s in enumerate(starts):
        e = starts[k + 1] if k + 1 < len(starts) else len(numbered)
        head = numbered[s][1]
        if head[3:].lstrip().startswith(PLACEHOLDER):
            continue  # 模板占位记录
        body = [ln for _, ln in numbered[s:e]]
        while body and not body[-1].strip():
            body.pop()
        # 记录末尾的分隔线「---」不算记录内容
        while body and re.fullmatch(r"-{3,}", body[-1].strip()):
            body.pop()
            while body and not body[-1].strip():
                body.pop()
        records.append((numbered[s][0], "\n".join(body)))
    return records


def records_decisions(text):
    lines = trim_blank_edges(normalize(text))
    numbered = strip_code_blocks(list(enumerate(lines, 1)))
    records = []
    in_table = False
    header = None
    date_col = 0
    seen_sep = False
    for no, line in numbered:
        if not line.strip().startswith("|"):
            if in_table and records:
                break  # 只看第一张表（与 check_logs.py 一致）
            in_table = False
            continue
        cells = split_row(line)
        if not in_table:
            in_table, header, seen_sep = True, cells, False
            hits = [k for k, c in enumerate(cells) if c.startswith("日期") or c.lower().startswith("date")]
            date_col = hits[0] if hits else 0
            continue
        if is_separator(cells):
            seen_sep = True
            continue
        date_cell = cells[date_col] if date_col < len(cells) else ""
        if date_cell.startswith(PLACEHOLDER):
            continue  # 模板占位行
        records.append((no, " | ".join(cells)))
    return records


def records_daily(text):
    lines = trim_blank_edges(normalize(text))
    return [(no, line) for no, line in enumerate(lines, 1) if line.strip()]


KINDS = {
    "handoff": ("交接日志", records_handoff, "prefix"),
    "decisions": ("决策日志", records_decisions, "prefix"),
    "daily": ("每日日志", records_daily, "subsequence"),
}


# ---------- 比较 ----------

def compare(old, new, mode):
    """返回问题列表：(类型, 旧记录, 新记录或 None)。"""
    problems = []
    if mode == "prefix":
        n = min(len(old), len(new))
        k = 0
        while k < n and old[k][1] == new[k][1]:
            k += 1
        if k == n:
            if len(old) > len(new):
                for rec in old[len(new):]:
                    problems.append(("删除", rec, None))
            return problems
        # 第 k 条不同：看旧记录是否还在新版本后面出现（出现了说明中间插入或前面被删）
        old_rest = [r[1] for r in old[k:]]
        new_rest = [r[1] for r in new[k:]]
        if old[k][1] in new_rest:
            problems.append(("不在末尾追加", old[k], new[k]))
        elif new[k][1] in old_rest:
            problems.append(("删除", old[k], new[k]))
        else:
            problems.append(("修改", old[k], new[k]))
        # 其余旧记录里，完全找不到的也列出来
        new_texts = [r[1] for r in new]
        for rec in old[k + 1:]:
            if rec[1] not in new_texts:
                problems.append(("删除或修改", rec, None))
        return problems

    # subsequence：旧行必须按顺序出现在新版本里
    j = 0
    new_texts = [r[1] for r in new]
    missing = []
    for rec in old:
        try:
            j = new_texts.index(rec[1], j) + 1
        except ValueError:
            missing.append(rec)
    for rec in missing:
        problems.append(("修改或删除", rec, None))
    return problems


# ---------- git ----------

class Repo:
    def __init__(self, project):
        if shutil.which("git") is None:
            raise Skip("找不到 git 命令")
        code, out = git(project, "rev-parse", "--is-inside-work-tree", check=False)
        if code != 0 or out.strip() != "true":
            raise Skip("不在 git 仓库里")
        code, _ = git(project, "rev-parse", "--verify", "-q", "HEAD", check=False)
        if code != 0:
            raise Skip("git 仓库还没有任何提交")
        _, shallow = git(project, "rev-parse", "--is-shallow-repository")
        if shallow.strip() == "true":
            raise Skip("这是浅克隆，git 历史不全（CI 里请用 fetch-depth: 0）")
        _, top = git(project, "rev-parse", "--show-toplevel")
        self.top = Path(top.strip())

    def rel(self, path):
        return Path(path).resolve().relative_to(self.top.resolve()).as_posix()

    def resolve(self, ref):
        code, out = git(self.top, "rev-parse", "--verify", "-q", f"{ref}^{{commit}}", check=False)
        if code != 0:
            raise Skip(f"找不到提交 {ref}")
        return out.strip()

    def history(self, relpath, until=None):
        """返回 [(提交, 该提交里的路径)]，按时间从旧到新；跟随改名。"""
        args = ["log", "--follow", "--name-only", "--format=%x01%H", "--reverse"]
        if until:
            args.append(until)
        args += ["--", relpath]
        _, out = git(self.top, *args)
        versions, commit = [], None
        for line in out.splitlines():
            if line.startswith("\x01"):
                commit = line[1:].strip()
            elif line.strip() and commit:
                versions.append((commit, line.strip()))
                commit = None
        # 同一提交只保留一次
        seen, result = set(), []
        for c, p in versions:
            if c not in seen:
                seen.add(c)
                result.append((c, p))
        return result

    def show(self, commit, path):
        code, out = git(self.top, "show", f"{commit}:{path}", check=False, binary=True)
        return None if code != 0 else out.decode("utf-8", "replace")

    def staged(self, relpath):
        code, out = git(self.top, "show", f":{relpath}", check=False, binary=True)
        return None if code != 0 else out.decode("utf-8", "replace")

def read_current(repo, path, relpath, staged):
    if staged:
        return repo.staged(relpath)
    if not path.is_file():
        return None
    return path.read_text(encoding="utf-8")


def check_file(repo, path, kind, base, staged, rep):
    label, parse, mode = KINDS[kind]
    relpath = repo.rel(path)
    versions = []
    hist = repo.history(relpath, until=base)
    if base:
        # 只比较 base 时的版本和当前版本
        hist = hist[-1:]
    for commit, p in hist:
        text = repo.show(commit, p)
        if text is not None:
            versions.append((commit[:8], text))
    if not versions:
        rep.notes.append(f"{relpath}: 在 git 历史里没有提交过，跳过只追加检查")
        return
    current = read_current(repo, path, relpath, staged)
    rep.files += 1
    if current is None:
        rep.errors.append(f"{relpath}: {label}文件被删除（{versions[-1][0]} 里还有）")
        return
    versions.append(("暂存区" if staged else "工作区", current))
    if base:
        pairs = [(versions[0], versions[-1])] if len(versions) > 1 else []
    else:
        pairs = list(zip(versions, versions[1:]))
    for (old_name, old_text), (new_name, new_text) in pairs:
        for kind_p, old_rec, new_rec in compare(parse(old_text), parse(new_text), mode):
            head = old_rec[1].splitlines()[0]
            line_no = old_rec[0]
            msg = f"{label}：{old_name} -> {new_name}，旧记录被{kind_p}：「{short(head)}」"
            if new_rec is not None and kind_p == "修改":
                x, y = first_diff(old_rec[1], new_rec[1])
                if x is not None:
                    line_no = old_rec[0] + old_rec[1].split("\n").index(x)
                    msg += f"；旧：「{short(x)}」"
                if y is not None:
                    msg += f"，现在：「{short(y)}」"
                else:
                    msg += "，这一行现在没有了"
            elif new_rec is not None and kind_p == "不在末尾追加":
                msg += f"；现在这里是：「{short(new_rec[1].splitlines()[0])}」"
            where = f"{relpath}:{line_no}"
            rep.errors.append(f"{where}: {msg}")


def check_project(project, base_ref, staged, rep):
    project = Path(project)
    if not project.is_dir():
        rep.errors.append(f"{project}: 不是目录")
        return
    try:
        repo = Repo(project)
        base = repo.resolve(base_ref) if base_ref else None
    except Skip as exc:
        rep.skipped.append(f"{project}: {exc}，没有可比的 git 历史，跳过只追加检查")
        return
    except ValueError:
        rep.errors.append(f"{project}: 路径解析失败")
        return

    targets = [
        (project / "docs" / "handoff.md", "handoff"),
        (project / "memory" / "decisions.md", "decisions"),
    ]
    logs = project / "logs"
    daily = set(p for p in logs.glob("*.md")) if logs.is_dir() else set()
    # 历史上有、现在被删掉的每日日志
    try:
        logs_rel = repo.rel(logs)
    except ValueError:
        logs_rel = None
    for path, kind in targets:
        relpath = repo.rel(path)
        if not path.exists() and not repo.history(relpath):
            rep.notes.append(f"{relpath}: 文件不存在，也没有提交过，跳过")
            continue
        check_file(repo, path, kind, base, staged, rep)
    tracked_daily = set()
    if logs_rel:
        _, out = git(repo.top, "log", "--format=", "--name-only", "--", logs_rel)
        for line in out.splitlines():
            line = line.strip()
            if line and DAILY_NAME.match(Path(line).name) and Path(line).parent.as_posix() == logs_rel:
                tracked_daily.add(repo.top / line)
    for path in sorted(daily | {p for p in tracked_daily if DAILY_NAME.match(p.name)}):
        check_file(repo, path, "daily", base, staged, rep)


class Report:
    def __init__(self):
        self.errors, self.notes, self.skipped = [], [], []
        self.files = 0


DOC_EN = """Use git history to check that the handoff log, decision log, and daily logs are append-only.

Usage:
    python3 scripts/check_append_only.py [--base <commit>] [--staged] [--lang zh|en] <project-dir> [<project-dir> ...]

Files checked (relative to the project directory):
    docs/handoff.md        handoff log: one record = from a "## " heading line to just before the next "## "
    memory/decisions.md    decision log: one record = one decision row in the table
    logs/*.md              daily logs: a daily log is filled in gradually during the day, so a "record" = one line;
                           also, a daily log file that was once committed must not be deleted or renamed

How versions are compared:
    - Find the git repository that contains the project directory, and collect every committed version of
      each log file in chronological order, plus the current version (the working tree file by default,
      or the staged file with --staged).
    - By default, consecutive versions are compared one pair at a time (previous commit -> next commit ->
      current version), so history before the previous commit is checked too; --base <commit> only compares
      the version at <commit> with the current version.
    - Records that exist in an older version must be kept unchanged and in the same order in the newer version.
      Handoff and decision logs: the old records must be the leading part of the new records; new records
      can only be added at the end.
      Daily logs: content is added within sections during the day, so new lines may be inserted in the
      middle, but existing lines must not be changed or deleted.
    - If an old record was modified or deleted, or a log file was deleted or renamed: error.

Whitespace and template placeholders:
    - Whitespace: trailing whitespace on each line, blank lines at the start and end of the file, and
      Windows line endings (CRLF) are ignored. Changes to leading indentation or to whitespace within a
      line count as modifications.
    - Template placeholders: handoff entries or decision rows whose date is still the literal YYYY-MM-DD
      are treated as placeholders, not records; deleting or replacing them once the first real record is
      written does not count as deleting an old record.
      Placeholder lines in the daily log template (for example "(What was merged and what was sent back today.)")
      count as existing content once committed; you can append content below them or at the end of the file
      without deleting them, but rewriting or deleting them is reported as an error.
      If you want to fill in a placeholder line directly, do it before committing that log.

When there is no git history:
    - If git is not installed, the project is not in a git repository, the repository has no commits yet,
      the repository is a shallow clone (incomplete history), or the commit given with --base does not
      exist: the reason is printed, the check is skipped, and the exit code is 0 (not a failure).
    - If a log file was never committed in the history: a note is printed and the file is skipped.

Limitations (what this check cannot catch):
    - An old record that was changed and later changed back between two commits, with the intermediate
      state never committed: only committed versions and the current version are compared, so the
      intermediate state is not seen and the change is not detected.
    - If the git history was rewritten (for example by rebase, amend, or force push), versions from before
      the rewrite may no longer be in the history, and modifications or deletions that happened then may
      be missed.
    - When there is no usable git history, or the repository is a shallow clone, the check is skipped
      without an error; skipped does not mean passed.
    - Only the handoff, decision, and daily logs are checked, not Issues, PRs, or role cards.

Message language:
    - Chinese by default. Add --lang en (or --lang=en), or set the environment variable
      AGENT_ORG_OS_LANG=en, to get English messages and this help; --lang takes precedence over the
      environment variable. --lang only accepts zh or en.

Uses only the Python standard library and git commands. Exit code 0 if everything passes (or is skipped),
1 if there are problems, 2 for usage errors.
"""


def main(argv):
    global LANG
    argv, LANG, err = split_lang(argv)
    if err:
        print(err, file=sys.stderr)
        return 2
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("projects", nargs="*")
    parser.add_argument("--base")
    parser.add_argument("--staged", action="store_true")
    parser.add_argument("-h", "--help", action="store_true")
    try:
        args = parser.parse_args(argv)
    except SystemExit:
        return 2
    en = LANG == "en"
    if args.help or not args.projects:
        print(DOC_EN.strip() if en else __doc__.strip())
        return 0 if args.help else 2
    rep = Report()
    for project in args.projects:
        check_project(project, args.base, args.staged, rep)
    for x in rep.skipped:
        print(f"[skipped] {tr(x)}" if en else f"[跳过] {x}")
    for n in rep.notes:
        print(f"[note] {tr(n)}" if en else f"[提示] {n}")
    if rep.errors:
        seen = set()
        for e in rep.errors:
            if e not in seen:
                seen.add(e)
                print(f"[error] {tr(e)}" if en else f"[错误] {e}")
        if en:
            n_err = len(seen)
            print(f"\nAppend-only check failed: {rep.files} file{'s' if rep.files != 1 else ''}, "
                  f"{n_err} problem{'s' if n_err != 1 else ''}. If something was written wrong, append a correction; don't edit old records.")
        else:
            print(f"\n只追加检查未通过：{rep.files} 个文件，{len(seen)} 个问题。写错了请追加一条更正，不要改旧记录。")
        return 1
    if rep.files == 0 and rep.skipped:
        print("Append-only check skipped (no usable git history); this does not count as a failure." if en
              else "只追加检查已跳过（没有可用的 git 历史），不算失败。")
        return 0
    if en:
        print(f"Append-only check passed: {rep.files} file{'s' if rep.files != 1 else ''}, 0 problems.")
    else:
        print(f"只追加检查通过：{rep.files} 个文件，0 个问题。")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
