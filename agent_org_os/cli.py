"""Command-line interface for Agent Organization OS (standard library only)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import BlueprintError, LANGS, load_blueprint, loc, simulate, validate

MSG = {
    "en": {
        "desc": "Agent Organization OS starter CLI: validate an org blueprint, dry-run task dispatch, export a standup board.",
        "valid": "Blueprint is valid: {roles} roles, {missions} missions.",
        "invalid": "Blueprint is invalid:",
        "warn": "warning",
        "error": "error",
        "missions": "Missions",
        "wrote": "Board written to {path}",
    },
    "zh": {
        "desc": "智能体组织操作系统起步 CLI：校验组织蓝图、干跑任务派发、导出站会看板。",
        "valid": "蓝图有效：{roles} 个角色，{missions} 个任务目标。",
        "invalid": "蓝图无效：",
        "warn": "警告",
        "error": "错误",
        "missions": "任务目标",
        "wrote": "看板已写入 {path}",
    },
    "fr": {
        "desc": "CLI de démarrage d'Agent Organization OS : valider un plan d'organisation, simuler la répartition des tâches, exporter un tableau de stand-up.",
        "valid": "Plan valide : {roles} rôles, {missions} missions.",
        "invalid": "Plan invalide :",
        "warn": "avertissement",
        "error": "erreur",
        "missions": "Missions",
        "wrote": "Tableau écrit dans {path}",
    },
}

BOARD = {
    "en": {
        "title": "Dispatch board", "org": "Organization", "mission": "Mission", "goal": "Goal",
        "dry": "Dry run: nothing was executed, sent or published. Approval gates are shown as they would apply; in a dry run they are recorded as approved.",
        "timeline": "Timeline", "tasks": "Tasks",
        "cols": ["Task", "Title", "Assigned to", "Depends on", "Risk", "Approval gate", "Artifact", "Status"],
        "none": "—", "roles": "Roles", "role_cols": ["Role", "Kind", "Handles"],
        "steps": {
            "mission": "{actor} sets the mission",
            "decompose": "{actor} breaks the mission into {n} tasks: {tasks}",
            "route": "{actor} routes {task} to {to} ({reason})",
            "escalate": "{task}: escalated to {to} ({condition})",
            "work": "{actor} works on {task}",
            "gate": "{task}: approval gate “{gate}” waits for {approver}",
            "artifact": "{actor} delivers the artifact of {task}: {artifact}",
            "report": "{actor} reports the board to {to}",
        },
        "human": "human", "agent": "AI agent", "done": "done",
    },
    "zh": {
        "title": "派发看板", "org": "组织", "mission": "任务目标", "goal": "目标",
        "dry": "干跑：没有执行、发送或发布任何东西。审批关口按规则显示；干跑中记为已批准。",
        "timeline": "时间线", "tasks": "任务",
        "cols": ["任务", "标题", "派给", "依赖", "风险", "审批关口", "交付物", "状态"],
        "none": "—", "roles": "角色", "role_cols": ["角色", "类型", "负责标签"],
        "steps": {
            "mission": "{actor} 下达任务目标",
            "decompose": "{actor} 把任务目标拆成 {n} 个任务：{tasks}",
            "route": "{actor} 把 {task} 派给 {to}（{reason}）",
            "escalate": "{task}：升级给 {to}（{condition}）",
            "work": "{actor} 开始做 {task}",
            "gate": "{task}：审批关口「{gate}」等待 {approver}",
            "artifact": "{actor} 交付 {task} 的成果：{artifact}",
            "report": "{actor} 把看板汇报给 {to}",
        },
        "human": "人类", "agent": "AI 成员", "done": "完成",
    },
    "fr": {
        "title": "Tableau de répartition", "org": "Organisation", "mission": "Mission", "goal": "Objectif",
        "dry": "Simulation : rien n'a été exécuté, envoyé ni publié. Les points d'approbation sont affichés tels qu'ils s'appliqueraient ; en simulation, ils sont notés comme approuvés.",
        "timeline": "Chronologie", "tasks": "Tâches",
        "cols": ["Tâche", "Titre", "Confiée à", "Dépend de", "Risque", "Point d'approbation", "Livrable", "Statut"],
        "none": "—", "roles": "Rôles", "role_cols": ["Rôle", "Type", "Prend en charge"],
        "steps": {
            "mission": "{actor} fixe la mission",
            "decompose": "{actor} découpe la mission en {n} tâches : {tasks}",
            "route": "{actor} confie {task} à {to} ({reason})",
            "escalate": "{task} : remontée à {to} ({condition})",
            "work": "{actor} travaille sur {task}",
            "gate": "{task} : le point d'approbation « {gate} » attend {approver}",
            "artifact": "{actor} livre le livrable de {task} : {artifact}",
            "report": "{actor} présente le tableau à {to}",
        },
        "human": "humain", "agent": "agent IA", "done": "terminée",
    },
}


def _cell(text) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def render_board(bp: dict, run: dict, lang: str) -> str:
    t = BOARD[lang]
    roles = run["roles"]

    def rname(rid):
        return loc(roles[rid].get("name"), lang) if rid in roles else str(rid)

    mission = run["mission"]
    out = [f"# {t['title']} · {loc(mission.get('title'), lang)}", ""]
    out.append(f"- {t['org']}: {loc(bp.get('name'), lang)}")
    out.append(f"- {t['mission']}: {mission.get('id')}")
    if mission.get("goal"):
        out.append(f"- {t['goal']}: {loc(mission.get('goal'), lang)}")
    out += ["", f"> {t['dry']}", ""]

    out += [f"## {t['roles']}", "", "| " + " | ".join(t["role_cols"]) + " |", "|---|---|---|"]
    for r in bp["roles"]:
        kind = t["human"] if r.get("kind") == "human" else t["agent"]
        handles = ", ".join(r.get("handles", []) or []) or t["none"]
        out.append(f"| {_cell(loc(r.get('name'), lang))} ({r['id']}) | {kind} | {_cell(handles)} |")
    out.append("")

    out += [f"## {t['timeline']}", ""]
    for n, ev in enumerate(run["events"], 1):
        tpl = t["steps"][ev["step"]]
        text = tpl.format(
            actor=rname(ev["actor"]) if "actor" in ev else "",
            to=rname(ev["to"]) if "to" in ev else "",
            task=ev.get("task", ""),
            reason=ev.get("reason", ""),
            condition=ev.get("condition", ""),
            gate=ev.get("gate", ""),
            approver=rname(ev["approver"]) if "approver" in ev else "",
            artifact=loc(ev.get("artifact"), lang) or t["none"],
            n=len(ev.get("tasks", []) or []),
            tasks=", ".join(ev.get("tasks", []) or []),
        )
        out.append(f"{n}. {text}")
    out.append("")

    out += [f"## {t['tasks']}", "", "| " + " | ".join(t["cols"]) + " |", "|" + "---|" * len(t["cols"])]
    for task in run["tasks"]:
        gates = "; ".join(f"{g['gate']} → {rname(g['approver'])}" for g in task["gates"]) or t["none"]
        deps = ", ".join(task["depends_on"]) or t["none"]
        out.append("| " + " | ".join(_cell(x) for x in [
            task["id"], loc(task["title"], lang), rname(task["assignee"]), deps, task["risk"],
            gates, loc(task["artifact"], lang) or t["none"], t["done"],
        ]) + " |")
    out += ["", "---", "", "© One AI Team · MIT License", ""]
    return "\n".join(out)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="agent-org-os", description=MSG["en"]["desc"])
    p.add_argument("--version", action="version", version=f"agent-org-os {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    def common(sp):
        sp.add_argument("blueprint", help="path to org blueprint (.json, .yaml or .yml)")
        sp.add_argument("--lang", choices=LANGS, default="en", help="output language (default: en)")

    common(sub.add_parser("validate", help="validate roles, routing, escalation and missions"))
    sp = sub.add_parser("simulate", help="dry-run task dispatch for one mission")
    common(sp)
    sp.add_argument("--mission", help="mission id (default: the first mission)")
    sp.add_argument("--json", action="store_true", help="print the simulation as JSON")
    sp = sub.add_parser("board", help="export a markdown standup / dispatch board")
    common(sp)
    sp.add_argument("--mission", help="mission id (default: the first mission)")
    sp.add_argument("-o", "--output", help="write the board to this file instead of stdout")
    sp = sub.add_parser("missions", help="list missions in a blueprint")
    common(sp)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    lang = args.lang
    m = MSG[lang]
    try:
        bp = load_blueprint(args.blueprint)
    except BlueprintError as exc:
        print(f"{m['error']}: {exc}", file=sys.stderr)
        return 1
    errors, warnings = validate(bp)
    for w in warnings:
        print(f"{m['warn']}: {w}", file=sys.stderr)
    if errors:
        print(m["invalid"], file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    if args.command == "validate":
        print(m["valid"].format(roles=len(bp["roles"]), missions=len(bp.get("missions") or [])))
        return 0

    if args.command == "missions":
        print(f"{m['missions']}:")
        for mission in bp.get("missions") or []:
            print(f"  {mission['id']}\t{loc(mission.get('title'), lang)}")
        return 0

    try:
        run = simulate(bp, args.mission)
    except BlueprintError as exc:
        print(f"{m['error']}: {exc}", file=sys.stderr)
        return 1

    if args.command == "simulate" and args.json:
        payload = {"mission": run["mission"].get("id"), "tasks": run["tasks"], "events": run["events"]}
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    board = render_board(bp, run, lang)
    if args.command == "board" and args.output:
        Path(args.output).write_text(board, encoding="utf-8")
        print(m["wrote"].format(path=args.output))
        return 0
    print(board)
    return 0


if __name__ == "__main__":
    sys.exit(main())
