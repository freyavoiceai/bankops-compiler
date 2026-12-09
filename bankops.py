"""Compile a reviewed scope into a linear, declarative workflow."""
import argparse
import json
import re
import sys
from pathlib import Path


# Privacy classifications are controlled by the compiler, never by the input.
TOOLS = {"card.delivery_status": "private", "card.delivery_guidance": "public"}
IDENTIFIER = re.compile(r"[a-z][a-z0-9_.-]{0,63}")


class ScopeError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise ScopeError(message)


def fields(value, keys, path):
    require(isinstance(value, dict), f"{path} must be an object")
    require(set(value) == set(keys), f"{path} requires exactly {', '.join(keys)}")


def nonempty(value, path):
    require(isinstance(value, str) and value.strip(), f"{path} must be nonempty text")


def identifier(value, path):
    require(isinstance(value, str) and IDENTIFIER.fullmatch(value), f"invalid {path}")


def unique_records(records, path, allow_empty=False):
    require(isinstance(records, list) and (records or allow_empty), f"invalid {path} list")
    seen = set()
    for index, row in enumerate(records):
        require(isinstance(row, dict), f"{path}[{index}] must be an object")
        key = row.get("id")
        identifier(key, f"{path}[{index}].id")
        require(key not in seen, f"duplicate {path} id: {key}")
        seen.add(key)
    return seen


def compile_scope(scope):
    fields(scope, ["version", "id", "sources", "conflicts", "steps"], "scope")
    require(type(scope["version"]) is int and scope["version"] == 1, "unsupported scope version")
    identifier(scope["id"], "scope.id")
    source_ids = unique_records(scope["sources"], "sources")
    for source in scope["sources"]:
        fields(source, ["id", "decision"], "source")
        nonempty(source["decision"], "source.decision")

    unique_records(scope["conflicts"], "conflicts", allow_empty=True)
    for conflict in scope["conflicts"]:
        require(conflict.get("status") == "resolved", f"unresolved conflict: {conflict['id']}")
        fields(conflict, ["id", "status", "resolution", "source"], "resolved conflict")
        nonempty(conflict["resolution"], "conflict.resolution")
        identifier(conflict["source"], "conflict.source")
        require(conflict["source"] in source_ids, "unknown conflict source")

    steps = scope["steps"]
    unique_records(steps, "steps")
    nodes = []
    verified = False
    for index, step in enumerate(steps):
        kind = step.get("kind")
        require(kind in ("say", "verify_identity", "call", "end"), "unknown step kind")
        keys = ["id", "kind", "source"]
        if kind == "say":
            keys.append("text")
        if kind == "call":
            keys.append("tool")
        fields(step, keys, f"step {step['id']}")
        identifier(step["source"], "step.source")
        require(step["source"] in source_ids, f"unknown source on {step['id']}")
        require((kind == "end") == (index == len(steps) - 1), "end must occur only as the final step")
        node = dict(step)
        if kind != "end":
            node["next"] = steps[index + 1]["id"]
        if kind == "say":
            nonempty(step["text"], "step.text")
        elif kind == "verify_identity":
            node["on_failure"] = {"action": "stop"}
            verified = True
        elif kind == "call":
            tool = step["tool"]
            identifier(tool, "step.tool")
            require(tool in TOOLS, f"unregistered tool: {tool}")
            require(TOOLS[tool] == "public" or verified, f"identity verification required before {tool}")
            node["on_failure"] = {"action": "stop"}
        nodes.append(node)

    return {"workflow_version": 1, "id": scope["id"], "entry": steps[0]["id"], "nodes": nodes}


def unique_json_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key: {key}")
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scope", type=Path)
    args = parser.parse_args()
    try:
        scope = json.loads(args.scope.read_text(encoding="utf-8"), object_pairs_hook=unique_json_object)
        workflow = compile_scope(scope)
    except (OSError, ValueError) as error:
        print(f"Compilation failed: {error}", file=sys.stderr)
        return 1
    print(json.dumps(workflow, indent=2, sort_keys=True, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
