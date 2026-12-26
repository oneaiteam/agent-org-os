"""Minimal YAML subset loader (standard library only).

Supported: nested mappings, block lists, lists of mappings, plain and quoted
scalars, inline lists [a, b] and inline maps {a: b}, comments, booleans,
null and numbers. Not supported: anchors, tags, multi-line strings, multiple
documents. Blueprints that need those features should use JSON.
"""

from __future__ import annotations


class YamlError(ValueError):
    pass


def _strip_comment(line: str) -> str:
    out = []
    quote = None
    i = 0
    while i < len(line):
        ch = line[i]
        if quote:
            out.append(ch)
            if ch == "\\" and quote == '"' and i + 1 < len(line):
                out.append(line[i + 1])
                i += 2
                continue
            if ch == quote:
                quote = None
        elif ch in ("'", '"'):
            quote = ch
            out.append(ch)
        elif ch == "#" and (not out or out[-1] in " \t"):
            break
        else:
            out.append(ch)
        i += 1
    return "".join(out).rstrip()


def _split_inline(text: str) -> list[str]:
    parts, depth, quote, cur = [], 0, None, []
    for ch in text:
        if quote:
            cur.append(ch)
            if ch == quote:
                quote = None
            continue
        if ch in ("'", '"'):
            quote = ch
        elif ch in "[{":
            depth += 1
        elif ch in "]}":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    tail = "".join(cur).strip()
    if tail:
        parts.append(tail)
    return parts


def _scalar(text: str):
    text = text.strip()
    if text == "":
        return None
    if len(text) >= 2 and text[0] == text[-1] and text[0] in ("'", '"'):
        body = text[1:-1]
        if text[0] == '"':
            body = body.replace('\\"', '"').replace("\\n", "\n").replace("\\\\", "\\")
        else:
            body = body.replace("''", "'")
        return body
    if text.startswith("[") and text.endswith("]"):
        inner = text[1:-1].strip()
        return [_scalar(p) for p in _split_inline(inner)] if inner else []
    if text.startswith("{") and text.endswith("}"):
        inner = text[1:-1].strip()
        result = {}
        for part in _split_inline(inner) if inner else []:
            k, sep, v = _partition_key(part)
            if not sep:
                raise YamlError(f"invalid inline map entry: {part}")
            result[str(_scalar(k))] = _scalar(v)
        return result
    low = text.lower()
    if low in ("true", "yes", "on"):
        return True
    if low in ("false", "no", "off"):
        return False
    if low in ("null", "~"):
        return None
    try:
        return int(text)
    except ValueError:
        pass
    try:
        return float(text)
    except ValueError:
        pass
    return text


def _partition_key(text: str):
    """Split 'key: value' at the first ':' that is outside quotes and followed by a space or end."""
    quote = None
    depth = 0
    for i, ch in enumerate(text):
        if quote:
            if ch == quote:
                quote = None
            continue
        if ch in ("'", '"'):
            quote = ch
        elif ch in "[{":
            depth += 1
        elif ch in "]}":
            depth -= 1
        elif ch == ":" and depth == 0 and (i + 1 == len(text) or text[i + 1] == " "):
            return text[:i].strip(), ":", text[i + 1 :].strip()
    return text, "", ""


class _Parser:
    def __init__(self, text: str):
        self.lines = []
        for no, raw in enumerate(text.splitlines(), 1):
            if "\t" in raw[: len(raw) - len(raw.lstrip())]:
                raise YamlError(f"line {no}: tabs are not allowed for indentation")
            line = _strip_comment(raw)
            if not line.strip() or line.strip() == "---":
                continue
            indent = len(line) - len(line.lstrip(" "))
            self.lines.append((indent, line.strip(), no))
        self.pos = 0

    def parse(self):
        if not self.lines:
            return None
        value = self._block(self.lines[0][0])
        if self.pos != len(self.lines):
            raise YamlError(f"line {self.lines[self.pos][2]}: unexpected indentation")
        return value

    def _block(self, indent: int):
        _, content, _ = self.lines[self.pos]
        if content == "-" or content.startswith("- "):
            return self._list(indent)
        return self._map(indent)

    def _list(self, indent: int):
        items = []
        while self.pos < len(self.lines):
            ind, content, no = self.lines[self.pos]
            if ind < indent:
                break
            if ind > indent:
                raise YamlError(f"line {no}: unexpected indentation in list")
            if not (content == "-" or content.startswith("- ")):
                break
            rest = content[1:].strip()
            self.pos += 1
            if rest == "":
                if self.pos < len(self.lines) and self.lines[self.pos][0] > indent:
                    items.append(self._block(self.lines[self.pos][0]))
                else:
                    items.append(None)
            elif _partition_key(rest)[1] and not rest.startswith(("[", "{", "'", '"')):
                # list item that starts a mapping: rewrite as a virtual mapping line
                virt_indent = indent + 2
                self.lines.insert(self.pos, (virt_indent, rest, no))
                items.append(self._map(virt_indent))
            else:
                items.append(_scalar(rest))
        return items

    def _map(self, indent: int):
        result = {}
        while self.pos < len(self.lines):
            ind, content, no = self.lines[self.pos]
            if ind < indent:
                break
            if ind > indent:
                raise YamlError(f"line {no}: unexpected indentation in mapping")
            if content == "-" or content.startswith("- "):
                break
            key, sep, value = _partition_key(content)
            if not sep:
                raise YamlError(f"line {no}: expected 'key: value'")
            key = str(_scalar(key))
            if key in result:
                raise YamlError(f"line {no}: duplicate key '{key}'")
            self.pos += 1
            if value == "":
                nxt = self.lines[self.pos] if self.pos < len(self.lines) else None
                if nxt and (nxt[0] > indent or (nxt[0] == indent and (nxt[1] == "-" or nxt[1].startswith("- ")))):
                    result[key] = self._block(nxt[0])
                else:
                    result[key] = None
            else:
                result[key] = _scalar(value)
        return result


def loads(text: str):
    return _Parser(text).parse()
