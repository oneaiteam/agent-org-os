"""读书清单命令行。

用法：
    python -m reading_list add "书名" [--author 作者]
    python -m reading_list list
    python -m reading_list done 编号

数据存在本地 JSON 文件里，默认是当前目录下的 reading_list.json，
也可以用环境变量 READING_LIST_FILE 指定别的文件。只用 Python 标准库。
"""

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

DEFAULT_FILE = "reading_list.json"


class DataError(Exception):
    """数据文件读不了或格式不对。"""


def data_path() -> Path:
    return Path(os.environ.get("READING_LIST_FILE") or DEFAULT_FILE)


def load_books(path: Path) -> list:
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise DataError(f"读不了数据文件 {path}：{exc}") from exc
    books = data.get("books") if isinstance(data, dict) else None
    if not isinstance(books, list):
        raise DataError(f"数据文件 {path} 格式不对：应该是 {{\"books\": [...]}}")
    for book in books:
        if not isinstance(book, dict) or "id" not in book or "title" not in book:
            raise DataError(f"数据文件 {path} 格式不对：每本书要有 id 和 title")
    return books


def save_books(path: Path, books: list) -> None:
    """先写临时文件再替换，避免写到一半出错时损坏原文件。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps({"books": books}, ensure_ascii=False, indent=2) + "\n"
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".reading_list-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def next_id(books: list) -> int:
    return max((int(b["id"]) for b in books), default=0) + 1


def cmd_add(args, path: Path) -> int:
    title = args.title.strip()
    if not title:
        print("错误：书名不能为空", file=sys.stderr)
        return 1
    books = load_books(path)
    for book in books:
        if book["title"].strip().casefold() == title.casefold():
            print(f"已存在：{book['title']}")
            return 1
    book = {"id": next_id(books), "title": title, "author": (args.author or "").strip(), "read": False}
    books.append(book)
    save_books(path, books)
    print(f"已添加：{title}")
    return 0


def cmd_list(args, path: Path) -> int:
    books = load_books(path)
    if not books:
        print("暂无书目")
        return 0
    read_count = 0
    for book in books:
        mark = "x" if book.get("read") else " "
        read_count += 1 if book.get("read") else 0
        line = f"{book['id']}. [{mark}] {book['title']}"
        if book.get("author"):
            line += f" / {book['author']}"
        print(line)
    print(f"共 {len(books)} 本，已读 {read_count} 本")
    return 0


def cmd_done(args, path: Path) -> int:
    books = load_books(path)
    for book in books:
        if int(book["id"]) == args.id:
            if book.get("read"):
                print(f"已经读完：{book['title']}")
                return 0
            book["read"] = True
            save_books(path, books)
            print(f"已标记读完：{book['title']}")
            return 0
    print(f"错误：找不到编号 {args.id} 的书，用 list 看看现有编号", file=sys.stderr)
    return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m reading_list", description="读书清单：添加、列出、标记读完")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="添加一本书")
    p_add.add_argument("title", help="书名")
    p_add.add_argument("--author", default="", help="作者（可选）")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="列出全部书目和是否读完")
    p_list.set_defaults(func=cmd_list)

    p_done = sub.add_parser("done", help="按编号把一本书标记为读完")
    p_done.add_argument("id", type=int, help="书的编号（list 里每行开头的数字）")
    p_done.set_defaults(func=cmd_done)
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args, data_path())
    except DataError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
