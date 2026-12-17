"""Inspect checkpoint states and identify work that still needs evidence."""
import json
import re
import sys


def text_field(value, limit):
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= limit:
        raise ValueError("Expected bounded text.")
    return value.strip()


def run(data):
    phases = data["phases"]
    if not isinstance(phases, list) or not 1 <= len(phases) <= 60:
        raise ValueError("Supply a bounded phase list.")
    all_states = {"todo", "active", "blocked", "complete"}
    seen, unsupported, blocked, ready = set(), [], [], []
    for phase in phases:
        identifier = text_field(phase["id"], 32)
        if identifier in seen or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,31}", identifier):
            raise ValueError("Phase IDs must be unique and simple.")
        seen.add(identifier)
        state = phase["state"]
        if state not in all_states:
            raise ValueError("Unknown phase state.")
        evidence = phase.get("evidence")
        if evidence is not None:
            text_field(evidence, 500)
        if state == "complete" and evidence is None:
            unsupported.append(identifier)
        elif state == "blocked":
            blocked.append(identifier)
        elif state in ("todo", "active"):
            ready.append(identifier)
    return {"done": not (unsupported or blocked or ready), "needs_evidence": unsupported,
            "blocked": blocked, "open_phases": ready,
            "next_to_review": (unsupported + ready + blocked)[:1]}


def invalid_constant(value):
    raise ValueError("JSON numbers must be finite.")


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON field.")
        result[key] = value
    return result


if __name__ == "__main__":
    try:
        raw = sys.stdin.buffer.read(131073)
        if len(raw) > 131072:
            raise ValueError("Input exceeds 128 KiB.")
        data = json.loads(raw, parse_constant=invalid_constant, object_pairs_hook=unique_keys)
        if not isinstance(data, dict):
            raise ValueError("Input must be a JSON object.")
        result = run(data)
        print(json.dumps(result, ensure_ascii=True, allow_nan=False))
    except (ValueError, TypeError, KeyError, OverflowError, RecursionError):
        print("Invalid input. Check the skill's example, field types and limits.", file=sys.stderr)
        sys.exit(2)
