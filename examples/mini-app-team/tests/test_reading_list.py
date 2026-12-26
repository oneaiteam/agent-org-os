"""读书清单的测试。运行：python -m unittest（在 examples/mini-app-team/ 目录下）"""

import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path

from reading_list.cli import main


class ReadingListTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = Path(self.tmp.name) / "books.json"
        self._old_env = os.environ.get("READING_LIST_FILE")
        os.environ["READING_LIST_FILE"] = str(self.data)

    def tearDown(self):
        if self._old_env is None:
            os.environ.pop("READING_LIST_FILE", None)
        else:
            os.environ["READING_LIST_FILE"] = self._old_env
        self.tmp.cleanup()

    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(list(args))
        return code, out.getvalue(), err.getvalue()

    # 001 项目骨架
    def test_list_empty(self):
        code, out, _ = self.run_cli("list")
        self.assertEqual(code, 0)
        self.assertEqual(out, "暂无书目\n")

    # 002 添加和列出书目
    def test_add_two_then_list_shows_two(self):
        self.assertEqual(self.run_cli("add", "示例书 A"), (0, "已添加：示例书 A\n", ""))
        self.assertEqual(self.run_cli("add", "示例书 B"), (0, "已添加：示例书 B\n", ""))
        code, out, _ = self.run_cli("list")
        self.assertEqual(code, 0)
        self.assertEqual(out, "1. [ ] 示例书 A\n2. [ ] 示例书 B\n共 2 本，已读 0 本\n")
        saved = json.loads(self.data.read_text(encoding="utf-8"))
        self.assertEqual([b["title"] for b in saved["books"]], ["示例书 A", "示例书 B"])

    def test_add_duplicate_is_rejected(self):
        self.run_cli("add", "示例书 A")
        code, out, _ = self.run_cli("add", "示例书 A")
        self.assertEqual((code, out), (1, "已存在：示例书 A\n"))
        saved = json.loads(self.data.read_text(encoding="utf-8"))
        self.assertEqual(len(saved["books"]), 1)

    # 标记读完
    def test_done_marks_book_read(self):
        self.run_cli("add", "示例书 A")
        self.run_cli("add", "示例书 B")
        self.assertEqual(self.run_cli("done", "1"), (0, "已标记读完：示例书 A\n", ""))
        _, out, _ = self.run_cli("list")
        self.assertEqual(out, "1. [x] 示例书 A\n2. [ ] 示例书 B\n共 2 本，已读 1 本\n")

    def test_done_unknown_id_fails(self):
        self.run_cli("add", "示例书 A")
        code, _, err = self.run_cli("done", "9")
        self.assertEqual(code, 1)
        self.assertIn("找不到编号 9", err)

    def test_broken_data_file_is_reported(self):
        self.data.write_text("{not json", encoding="utf-8")
        code, _, err = self.run_cli("list")
        self.assertEqual(code, 2)
        self.assertIn("读不了数据文件", err)


if __name__ == "__main__":
    unittest.main()
