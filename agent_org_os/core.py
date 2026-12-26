"""Blueprint loading, validation, dry-run dispatch and board export.

Standard library only. A blueprint describes an AI organization: roles,
routing rules, escalation rules, approval gates and missions made of tasks.
"""

from __future__ import annotations

import json
from pathlib import Path

from . import yaml_lite

LANGS = ("en", "zh", "fr")
RISKS = ("low", "medium", "high")
ROLE_KINDS = ("human", "agent")


class BlueprintError(Exception):
    """Raised when a blueprint file cannot be read or parsed."""


def loc(value, lang: str) -> str:
    """Pick a localized string from a plain string or an {en, zh, fr} mapping."""
    if isinstance(value, dict):
        for key in (lang, "en", "zh", "fr"):
            if isinstance(value.get(key), str) and value[key].strip():
                return value[key]
        return ""
    if value is None:
        return ""
    return str(value)


def load_blueprint(path: str | Path):
    p = Path(path)
    try:
        text = p.read_text(encoding="utf-8")
    except OSError as exc:
        raise BlueprintError(f"cannot read {p}: {exc.strerror}") from exc
    try:
        if p.suffix.lower() in (".yaml", ".yml"):
            data = yaml_lite.loads(text)
        else:
            data = json.loads(text)
    except (ValueError, yaml_lite.YamlError) as exc:
        raise BlueprintError(f"cannot parse {p}: {exc}") from exc
    if not isinstance(data, dict):
        raise BlueprintError(f"{p}: the blueprint root must be a mapping")
    return data


def _is_text(v) -> bool:
    if isinstance(v, str):
        return bool(v.strip())
    if isinstance(v, dict):
        return any(isinstance(v.get(k), str) and v[k].strip() for k in LANGS)
    return False


def validate(bp: dict) -> tuple[list[str], list[str]]:
    """Return (errors, warnings). Errors make the blueprint unusable."""
    errors: list[str] = []
    warnings: list[str] = []

    if not _is_text(bp.get("name")):
        errors.append("missing 'name'")

    roles = bp.get("roles")
    role_ids: set[str] = set()
    if not isinstance(roles, list) or not roles:
        errors.append("'roles' must be a non-empty list")
        roles = []
    for i, role in enumerate(roles):
        where = f"roles[{i}]"
        if not isinstance(role, dict):
            errors.append(f"{where}: must be a mapping")
            continue
        rid = role.get("id")
        if not isinstance(rid, str) or not rid.strip():
            errors.append(f"{where}: missing 'id'")
            continue
        if rid in role_ids:
            errors.append(f"{where}: duplicate role id '{rid}'")
        role_ids.add(rid)
        if role.get("kind") not in ROLE_KINDS:
            errors.append(f"role '{rid}': 'kind' must be one of {', '.join(ROLE_KINDS)}")
        if not _is_text(role.get("name")):
            errors.append(f"role '{rid}': missing 'name'")
        elif isinstance(role.get("name"), dict):
            missing = [k for k in LANGS if not role["name"].get(k)]
            if missing:
                warnings.append(f"role '{rid}': name missing language(s) {', '.join(missing)}")
        handles = role.get("handles", [])
        if not isinstance(handles, list) or not all(isinstance(t, str) for t in handles):
            errors.append(f"role '{rid}': 'handles' must be a list of tags")

    owner = bp.get("owner")
    if owner not in role_ids:
        errors.append(f"'owner' must name an existing role (got {owner!r})")
    else:
        owner_role = next(r for r in roles if isinstance(r, dict) and r.get("id") == owner)
        if owner_role.get("kind") != "human":
            errors.append(f"owner role '{owner}' must have kind 'human'")
    humans = [r.get("id") for r in roles if isinstance(r, dict) and r.get("kind") == "human"]
    if len(humans) > 1:
        warnings.append(f"more than one human role: {', '.join(map(str, humans))}")

    dispatcher = bp.get("dispatcher")
    if dispatcher not in role_ids:
        errors.append(f"'dispatcher' must name an existing role (got {dispatcher!r})")

    # Routing
    routing = bp.get("routing", [])
    if not isinstance(routing, list):
        errors.append("'routing' must be a list")
        routing = []
    for i, rule in enumerate(routing):
        where = f"routing[{i}]"
        if not isinstance(rule, dict):
            errors.append(f"{where}: must be a mapping")
            continue
        if rule.get("to") not in role_ids:
            errors.append(f"{where}: 'to' names unknown role {rule.get('to')!r}")
        tags = rule.get("tags")
        if not isinstance(tags, list) or not tags or not all(isinstance(t, str) for t in tags):
            errors.append(f"{where}: 'tags' must be a non-empty list of tags")
    fallback = bp.get("fallback_route", dispatcher)
    if fallback not in role_ids:
        errors.append(f"'fallback_route' names unknown role {fallback!r}")

    # Approval gates
    gates = bp.get("approval_gates", [])
    gate_ids: set[str] = set()
    if not isinstance(gates, list):
        errors.append("'approval_gates' must be a list")
        gates = []
    for i, gate in enumerate(gates):
        where = f"approval_gates[{i}]"
        if not isinstance(gate, dict):
            errors.append(f"{where}: must be a mapping")
            continue
        gid = gate.get("id")
        if not isinstance(gid, str) or not gid:
            errors.append(f"{where}: missing 'id'")
            continue
        if gid in gate_ids:
            errors.append(f"{where}: duplicate gate id '{gid}'")
        gate_ids.add(gid)
        if gate.get("approver") not in role_ids:
            errors.append(f"gate '{gid}': approver names unknown role {gate.get('approver')!r}")
        triggers = gate.get("triggers")
        if not isinstance(triggers, list) or not triggers:
            errors.append(f"gate '{gid}': 'triggers' must be a non-empty list")

    # Escalation
    escalation = bp.get("escalation", [])
    if not isinstance(escalation, list):
        errors.append("'escalation' must be a list")
        escalation = []
    for i, rule in enumerate(escalation):
        where = f"escalation[{i}]"
        if not isinstance(rule, dict):
            errors.append(f"{where}: must be a mapping")
            continue
        if not isinstance(rule.get("when"), str) or not rule["when"]:
            errors.append(f"{where}: missing 'when'")
        if rule.get("to") not in role_ids:
            errors.append(f"{where}: 'to' names unknown role {rule.get('to')!r}")

    # Missions
    missions = bp.get("missions", [])
    if not isinstance(missions, list):
        errors.append("'missions' must be a list")
        missions = []
    mission_ids: set[str] = set()
    for i, mission in enumerate(missions):
        where = f"missions[{i}]"
        if not isinstance(mission, dict):
            errors.append(f"{where}: must be a mapping")
            continue
        mid = mission.get("id")
        if not isinstance(mid, str) or not mid:
            errors.append(f"{where}: missing 'id'")
            mid = f"#{i}"
        elif mid in mission_ids:
            errors.append(f"{where}: duplicate mission id '{mid}'")
        mission_ids.add(mid)
        if not _is_text(mission.get("title")):
            errors.append(f"mission '{mid}': missing 'title'")
        tasks = mission.get("tasks")
        if not isinstance(tasks, list) or not tasks:
            errors.append(f"mission '{mid}': 'tasks' must be a non-empty list")
            continue
        task_ids: set[str] = set()
        for j, task in enumerate(tasks):
            if not isinstance(task, dict):
                errors.append(f"mission '{mid}' task[{j}]: must be a mapping")
                continue
            tid = task.get("id")
            if not isinstance(tid, str) or not tid:
                errors.append(f"mission '{mid}' task[{j}]: missing 'id'")
                continue
            if tid in task_ids:
                errors.append(f"mission '{mid}': duplicate task id '{tid}'")
            task_ids.add(tid)
        for task in tasks:
            if not isinstance(task, dict) or not isinstance(task.get("id"), str):
                continue
            tid = task["id"]
            if not _is_text(task.get("title")):
                errors.append(f"mission '{mid}' task '{tid}': missing 'title'")
            tags = task.get("tags", [])
            if not isinstance(tags, list) or not all(isinstance(t, str) for t in tags):
                errors.append(f"mission '{mid}' task '{tid}': 'tags' must be a list of tags")
            if task.get("risk", "low") not in RISKS:
                errors.append(f"mission '{mid}' task '{tid}': 'risk' must be one of {', '.join(RISKS)}")
            if "assign_to" in task and task["assign_to"] not in role_ids:
                errors.append(f"mission '{mid}' task '{tid}': 'assign_to' names unknown role {task['assign_to']!r}")
            deps = task.get("depends_on", [])
            if not isinstance(deps, list):
                errors.append(f"mission '{mid}' task '{tid}': 'depends_on' must be a list")
                deps = []
            for dep in deps:
                if dep not in task_ids:
                    errors.append(f"mission '{mid}' task '{tid}': depends on unknown task {dep!r}")
                if dep == tid:
                    errors.append(f"mission '{mid}' task '{tid}': depends on itself")
            flags = task.get("flags", [])
            if not isinstance(flags, list) or not all(isinstance(f, str) for f in flags):
                errors.append(f"mission '{mid}' task '{tid}': 'flags' must be a list of strings")
        if not errors:
            try:
                _order(tasks)
            except ValueError as exc:
                errors.append(f"mission '{mid}': {exc}")
    return errors, warnings


def _order(tasks: list[dict]) -> list[dict]:
    """Stable topological order; raises ValueError on a dependency cycle."""
    by_id = {t["id"]: t for t in tasks}
    state: dict[str, int] = {}
    ordered: list[dict] = []

    def visit(tid: str, stack: list[str]):
        if state.get(tid) == 2:
            return
        if state.get(tid) == 1:
            cycle = stack[stack.index(tid):] + [tid]
            raise ValueError("dependency cycle: " + " -> ".join(cycle))
        state[tid] = 1
        for dep in by_id[tid].get("depends_on", []) or []:
            if dep in by_id:
                visit(dep, stack + [tid])
        state[tid] = 2
        ordered.append(by_id[tid])

    for t in tasks:
        visit(t["id"], [])
    return ordered


def route_task(bp: dict, task: dict) -> tuple[str, str]:
    """Return (role id, reason) for a task."""
    if task.get("assign_to"):
        return task["assign_to"], "explicit"
    tags = set(task.get("tags", []) or [])
    for rule in bp.get("routing", []) or []:
        hit = tags.intersection(rule.get("tags", []) or [])
        if hit:
            return rule["to"], "tag:" + sorted(hit)[0]
    return bp.get("fallback_route", bp.get("dispatcher")), "fallback"


def gates_for(bp: dict, task: dict) -> list[dict]:
    flags = set(task.get("flags", []) or [])
    if task.get("risk") == "high":
        flags.add("high_risk")
    return [g for g in bp.get("approval_gates", []) or [] if flags.intersection(g.get("triggers", []) or [])]


def escalation_for(bp: dict, condition: str):
    for rule in bp.get("escalation", []) or []:
        if rule.get("when") == condition:
            return rule.get("to")
    return None


def find_mission(bp: dict, mission_id: str | None) -> dict:
    missions = bp.get("missions") or []
    if not missions:
        raise BlueprintError("the blueprint has no missions")
    if mission_id is None:
        return missions[0]
    for m in missions:
        if m.get("id") == mission_id:
            return m
    known = ", ".join(str(m.get("id")) for m in missions)
    raise BlueprintError(f"unknown mission {mission_id!r}; available: {known}")


def simulate(bp: dict, mission_id: str | None = None) -> dict:
    """Dry-run one mission. Nothing is executed or sent; approvals are simulated as granted."""
    mission = find_mission(bp, mission_id)
    roles = {r["id"]: r for r in bp["roles"]}
    events: list[dict] = []
    owner = bp["owner"]
    dispatcher = bp["dispatcher"]

    events.append({"step": "mission", "actor": owner, "mission": mission["id"]})
    ordered = _order(mission["tasks"])
    events.append({"step": "decompose", "actor": dispatcher, "tasks": [t["id"] for t in ordered]})

    results = []
    for task in ordered:
        assignee, reason = route_task(bp, task)
        events.append({"step": "route", "actor": dispatcher, "task": task["id"], "to": assignee, "reason": reason})
        if reason == "fallback":
            esc = escalation_for(bp, "unrouted")
            if esc:
                events.append({"step": "escalate", "task": task["id"], "to": esc, "condition": "unrouted"})
        if task.get("risk") == "high":
            esc = escalation_for(bp, "high_risk")
            if esc:
                events.append({"step": "escalate", "task": task["id"], "to": esc, "condition": "high_risk"})
        gates = gates_for(bp, task)
        events.append({"step": "work", "actor": assignee, "task": task["id"]})
        gate_log = []
        for gate in gates:
            approver = gate["approver"]
            self_approval = approver == assignee
            events.append({"step": "gate", "task": task["id"], "gate": gate["id"], "approver": approver,
                           "self_approval": self_approval})
            gate_log.append({"gate": gate["id"], "approver": approver, "decision": "approved (dry-run)"})
        results.append({
            "id": task["id"],
            "title": task.get("title"),
            "assignee": assignee,
            "assignee_name": roles[assignee].get("name"),
            "route_reason": reason,
            "depends_on": list(task.get("depends_on", []) or []),
            "risk": task.get("risk", "low"),
            "gates": gate_log,
            "artifact": task.get("artifact"),
            "status": "done",
        })
        events.append({"step": "artifact", "actor": assignee, "task": task["id"], "artifact": task.get("artifact")})

    secretary = next((r["id"] for r in bp["roles"] if r["id"] == "secretary"), None)
    events.append({"step": "report", "actor": secretary or dispatcher, "to": owner})
    return {"mission": mission, "tasks": results, "events": events, "roles": roles}
