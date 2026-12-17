"""Check the shape of a user-requested message draft without sending it."""
import json
import re
import sys

PLACEHOLDER = re.compile(r"\{[^{}\r\n]{1,60}\}|\[(?:name|nama|date|tanggal|place|tempat|isi)[^\[\]\r\n]{0,40}\]", re.I)
PRIVATE_TOKEN = re.compile(r"-----BEGIN [^-]*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{25,}|github_pat_[A-Za-z0-9_]{20,}")

def run(data):
    draft = data["draft"]
    if not isinstance(draft, str) or not 1 <= len(draft.strip()) <= 3000:
        raise ValueError("Expected one bounded draft.")
    target_length = data.get("target_length")
    if target_length is not None and (type(target_length) is not int or not 1 <= target_length <= 3000):
        raise ValueError("Invalid length target.")
    warnings = []
    if PLACEHOLDER.search(draft):
        warnings.append("unfilled_placeholder")
    if PRIVATE_TOKEN.search(draft):
        warnings.append("credential_like_content")
    characters = len(draft)
    if target_length is not None and characters > target_length:
        warnings.append("over_requested_length")
    return {"characters": characters, "lines": len(draft.splitlines()), "flags": warnings,
            "state": "draft_only", "send_attempted": False}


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
