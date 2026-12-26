#!/usr/bin/env python3
"""Compliance check for the public repository (standard library only).

Fails (exit 1) when tracked-style text files contain:
- personal names that must not appear in public files,
- internal absolute paths,
- likely secrets or tokens,
- private repository links,
or when a JSON file does not parse, or an HTML file is malformed.

Usage: python3 scripts/check_compliance.py [root]
"""

from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv"}
TEXT_SUFFIXES = {".md", ".py", ".json", ".yaml", ".yml", ".html", ".css", ".js", ".yml", ".sh", ".txt", ".svg"}

# Built from pieces so this checker does not match its own source.
FORBIDDEN_NAMES = ["Hong" + "yu", "曹" + "宏宇"]
INTERNAL_PATHS = ["/" + "workspace", "/" + "home/box", "/" + "cursor/stores"]
PRIVATE_LINKS = ["github.com/" + "CaoMeng-labs", "github.com/" + "chy2021/"]
SECRET_PATTERNS = [
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"AIza[0-9A-Za-z_\-]{30,}"),
]

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class HtmlCheck(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.problems: list[str] = []
        self.has_html = False
        self.has_lang = False

    def handle_starttag(self, tag, attrs):
        if tag == "html":
            self.has_html = True
            self.has_lang = any(k == "lang" and v for k, v in attrs)
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack:
            self.problems.append(f"unexpected </{tag}>")
            return
        if self.stack[-1] != tag:
            self.problems.append(f"mismatched </{tag}>, open <{self.stack[-1]}>")
            if tag in self.stack:
                while self.stack and self.stack[-1] != tag:
                    self.stack.pop()
                self.stack.pop()
            return
        self.stack.pop()


def iter_files(root: Path):
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        if path.suffix.lower() in TEXT_SUFFIXES or path.name in {"LICENSE"}:
            yield path


def main(argv: list[str]) -> int:
    root = Path(argv[1] if len(argv) > 1 else ".").resolve()
    problems: list[str] = []
    checked = 0
    for path in iter_files(root):
        rel = path.relative_to(root).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            problems.append(f"{rel}: not valid UTF-8")
            continue
        checked += 1
        for no, line in enumerate(text.splitlines(), 1):
            for name in FORBIDDEN_NAMES:
                if name.lower() in line.lower():
                    problems.append(f"{rel}:{no}: forbidden personal name")
            for p in INTERNAL_PATHS:
                if p in line:
                    problems.append(f"{rel}:{no}: internal path")
            for p in PRIVATE_LINKS:
                if p in line:
                    problems.append(f"{rel}:{no}: private repository link")
            for pat in SECRET_PATTERNS:
                if pat.search(line):
                    problems.append(f"{rel}:{no}: possible secret or token")
        if path.suffix.lower() == ".json":
            try:
                json.loads(text)
            except ValueError as exc:
                problems.append(f"{rel}: invalid JSON: {exc}")
        if path.suffix.lower() in (".yaml", ".yml") and rel.startswith("examples/"):
            sys.path.insert(0, str(root))
            try:
                from agent_org_os import yaml_lite
                yaml_lite.loads(text)
            except Exception as exc:  # noqa: BLE001
                problems.append(f"{rel}: invalid YAML subset: {exc}")
        if path.suffix.lower() == ".html":
            parser = HtmlCheck()
            # Script and style bodies are raw text; '<' inside JavaScript is not markup.
            markup = re.sub(r"(?is)<(script|style)\b[^>]*>.*?</\1\s*>", lambda m: "<" + m.group(1) + "></" + m.group(1) + ">", text)
            parser.feed(markup)
            parser.close()
            for p in parser.problems:
                problems.append(f"{rel}: {p}")
            for tag in parser.stack:
                problems.append(f"{rel}: unclosed <{tag}>")
            if not parser.has_html:
                problems.append(f"{rel}: missing <html>")
            elif not parser.has_lang:
                problems.append(f"{rel}: <html> has no lang attribute")
            if re.search(r"""(?:src|href)\s*=\s*["']https?://""", text, re.I) and "demo/" in rel + "/":
                # demo pages must be self-contained; links to the repository are allowed on anchors only
                for m in re.finditer(r"""src\s*=\s*["'](https?://[^"']+)""", text, re.I):
                    problems.append(f"{rel}: external resource {m.group(1)}")
                if re.search(r"""<link[^>]+href\s*=\s*["']https?://""", text, re.I):
                    problems.append(f"{rel}: external stylesheet or resource link")

    if problems:
        print(f"compliance: {len(problems)} problem(s) in {checked} files")
        for p in problems:
            print("  - " + p)
        return 1
    print(f"compliance: OK ({checked} files checked)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
