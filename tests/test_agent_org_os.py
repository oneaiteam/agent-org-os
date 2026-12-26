"""Unit and validation tests for the Agent Organization OS starter CLI."""

import copy
import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from agent_org_os import yaml_lite  # noqa: E402
from agent_org_os.cli import main  # noqa: E402
from agent_org_os.core import load_blueprint, simulate, validate  # noqa: E402

COMPANY = ROOT / "examples" / "one-person-ai-company.json"
COMPANY_YAML = ROOT / "examples" / "one-person-ai-company.yaml"
FACTORY = ROOT / "examples" / "content-factory.json"


def run_cli(*args):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(list(args))
    return code, out.getvalue(), err.getvalue()


class ExampleTests(unittest.TestCase):
    def test_examples_are_valid(self):
        for path in (COMPANY, COMPANY_YAML, FACTORY):
            with self.subTest(path=path.name):
                errors, _ = validate(load_blueprint(path))
                self.assertEqual(errors, [])

    def test_yaml_matches_json(self):
        self.assertEqual(load_blueprint(COMPANY), load_blueprint(COMPANY_YAML))

    def test_six_roles(self):
        bp = load_blueprint(COMPANY)
        self.assertEqual(
            [r["id"] for r in bp["roles"]],
            ["owner", "dispatcher", "advisor", "editor", "business", "secretary"],
        )
        self.assertEqual(sum(1 for r in bp["roles"] if r["kind"] == "human"), 1)

    def test_examples_are_trilingual(self):
        for path in (COMPANY, FACTORY):
            bp = load_blueprint(path)
            for role in bp["roles"]:
                for lang in ("en", "zh", "fr"):
                    self.assertTrue(role["name"].get(lang), f"{path.name} {role['id']} {lang}")
            for mission in bp["missions"]:
                for task in mission["tasks"]:
                    for lang in ("en", "zh", "fr"):
                        self.assertTrue(task["title"].get(lang), f"{task['id']} {lang}")


class SimulationTests(unittest.TestCase):
    def setUp(self):
        self.bp = load_blueprint(COMPANY)

    def test_routing_and_gate(self):
        run = simulate(self.bp, "launch-brief")
        by_id = {t["id"]: t for t in run["tasks"]}
        self.assertEqual(by_id["T1"]["assignee"], "secretary")
        self.assertEqual(by_id["T2"]["assignee"], "editor")
        self.assertEqual(by_id["T3"]["assignee"], "advisor")
        self.assertEqual(by_id["T4"]["assignee"], "business")
        self.assertEqual([g["gate"] for g in by_id["T5"]["gates"]], ["owner-approval"])
        self.assertEqual(by_id["T5"]["gates"][0]["approver"], "owner")
        self.assertEqual(by_id["T1"]["gates"], [])

    def test_dependencies_respected(self):
        run = simulate(self.bp, "launch-brief")
        order = [t["id"] for t in run["tasks"]]
        for task in run["tasks"]:
            for dep in task["depends_on"]:
                self.assertLess(order.index(dep), order.index(task["id"]))

    def test_high_risk_escalates_to_advisor(self):
        run = simulate(self.bp, "pricing-test")
        escalations = [e for e in run["events"] if e["step"] == "escalate"]
        self.assertTrue(any(e["task"] == "P2" and e["to"] == "advisor" for e in escalations))

    def test_deterministic(self):
        self.assertEqual(simulate(self.bp), simulate(self.bp))


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.bp = load_blueprint(COMPANY)

    def errors_for(self, mutate):
        bp = copy.deepcopy(self.bp)
        mutate(bp)
        return validate(bp)[0]

    def test_unknown_route_target(self):
        errors = self.errors_for(lambda bp: bp["routing"][0].update(to="ghost"))
        self.assertTrue(any("unknown role" in e for e in errors))

    def test_owner_must_be_human(self):
        errors = self.errors_for(lambda bp: bp.update(owner="dispatcher"))
        self.assertTrue(any("human" in e for e in errors))

    def test_duplicate_role(self):
        errors = self.errors_for(lambda bp: bp["roles"].append(dict(bp["roles"][1])))
        self.assertTrue(any("duplicate role" in e for e in errors))

    def test_unknown_dependency(self):
        errors = self.errors_for(lambda bp: bp["missions"][0]["tasks"][1].update(depends_on=["ZZ"]))
        self.assertTrue(any("unknown task" in e for e in errors))

    def test_cycle(self):
        def mutate(bp):
            bp["missions"][0]["tasks"][0]["depends_on"] = ["T6"]
        errors = self.errors_for(mutate)
        self.assertTrue(any("cycle" in e for e in errors), errors)

    def test_bad_gate_approver(self):
        errors = self.errors_for(lambda bp: bp["approval_gates"][0].update(approver="nobody"))
        self.assertTrue(any("approver" in e for e in errors))

    def test_bad_escalation_target(self):
        errors = self.errors_for(lambda bp: bp["escalation"][0].update(to="nobody"))
        self.assertTrue(any("escalation" in e for e in errors))


class CliTests(unittest.TestCase):
    def test_validate_ok(self):
        code, out, _ = run_cli("validate", str(COMPANY))
        self.assertEqual(code, 0)
        self.assertIn("valid", out)

    def test_validate_languages(self):
        for lang, word in (("zh", "蓝图有效"), ("fr", "Plan valide"), ("en", "Blueprint is valid")):
            code, out, _ = run_cli("validate", str(FACTORY), "--lang", lang)
            self.assertEqual(code, 0)
            self.assertIn(word, out)

    def test_invalid_blueprint_exit_code(self):
        bp = json.loads(COMPANY.read_text(encoding="utf-8"))
        bp["dispatcher"] = "ghost"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text(json.dumps(bp), encoding="utf-8")
            code, _, err = run_cli("validate", str(path))
        self.assertEqual(code, 1)
        self.assertIn("dispatcher", err)

    def test_missing_file(self):
        code, _, err = run_cli("validate", str(ROOT / "examples" / "does-not-exist.json"))
        self.assertEqual(code, 1)
        self.assertIn("cannot read", err)

    def test_unknown_mission(self):
        code, _, err = run_cli("simulate", str(COMPANY), "--mission", "nope")
        self.assertEqual(code, 1)
        self.assertIn("unknown mission", err)

    def test_board_languages_and_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "board.md"
            code, out, _ = run_cli("board", str(FACTORY), "--mission", "daily-short", "--lang", "fr", "-o", str(target))
            self.assertEqual(code, 0)
            text = target.read_text(encoding="utf-8")
        self.assertIn("Tableau de répartition", text)
        self.assertIn("Propriétaire humain", text)
        self.assertIn("owner-approval", text)
        self.assertIn("© One AI Team", text)

    def test_simulate_json(self):
        code, out, _ = run_cli("simulate", str(COMPANY), "--json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["mission"], "launch-brief")
        self.assertEqual(len(data["tasks"]), 6)

    def test_module_entrypoint(self):
        proc = subprocess.run(
            [sys.executable, "-m", "agent_org_os", "validate", str(COMPANY_YAML)],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)


class YamlTests(unittest.TestCase):
    def test_subset(self):
        data = yaml_lite.loads("""
# comment
name: Demo
count: 3
ok: true
empty:
tags: [a, "b c"]
roles:
  - id: owner
    name: {en: Owner, zh: 负责人}
  - plain
nested:
  child:
    - x
""")
        self.assertEqual(data["name"], "Demo")
        self.assertEqual(data["count"], 3)
        self.assertIs(data["ok"], True)
        self.assertIsNone(data["empty"])
        self.assertEqual(data["tags"], ["a", "b c"])
        self.assertEqual(data["roles"][0]["name"]["zh"], "负责人")
        self.assertEqual(data["roles"][1], "plain")
        self.assertEqual(data["nested"]["child"], ["x"])

    def test_quoted_colon(self):
        self.assertEqual(yaml_lite.loads('a: "x: y" # tail'), {"a": "x: y"})


if __name__ == "__main__":
    unittest.main()
