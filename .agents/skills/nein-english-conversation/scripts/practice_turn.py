"""Plan one practice turn with bounded feedback, using language examples supplied by the assistant."""
import json
import sys


def short_text(value, limit=240):
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= limit:
        raise ValueError("Expected bounded nonempty text.")
    return value.strip()


def run(data):
    mode = data["mode"]
    if mode not in ("phrase", "roleplay", "pronunciation"):
        raise ValueError("Unknown practice mode.")
    register = data.get("register", "casual")
    if register not in ("casual", "neutral", "formal"):
        raise ValueError("Unknown register.")
    example = short_text(data["example"], 220)
    turn = {"mode": mode, "register": register, "example": example}
    if "one_feedback" in data:
        turn["one_feedback"] = short_text(data["one_feedback"], 280)
    if "next_turn" in data:
        turn["next_turn"] = short_text(data["next_turn"], 220)
    audio_reviewed = data.get("audio_reviewed", False)
    if type(audio_reviewed) is not bool:
        raise ValueError("Audio status must be boolean.")
    turn["pronunciation_scope"] = "reviewed_audio" if audio_reviewed else "example_only"
    return turn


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
