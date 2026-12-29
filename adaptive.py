"""Offline routing support. Only explicit feedback writes a local preference."""
import json
import os
from pathlib import Path
import tempfile

REASONS = {
    "format": "This integration plans slides and exports HTML only. Use HTML instead of PowerPoint?",
    "display_name": "The request matches a skill name in the catalog.",
    "intent": "The action and its context identify this skill.",
    "blocked_prerequisite": "A required skill was excluded. Review the prerequisites.",
    "no_match": "No active rule matched. Describe a specific task.",
    "excluded": "Only excluded signals remain.",
    "clarify": "Multiple alternatives remain. Choose one of the listed skills.",
    "comparison": "The request asks to compare the alternatives.",
    "explicit_id": "A named skill takes priority over keyword matches.",
    "preferred_option": "The current preference selects an offered alternative.",
    "preferred_tie": "The current preference breaks a tie in specificity.",
    "first_mention": "Equally specific matches are ordered by first mention.",
    "phrase_length": "The most specific matching phrase wins.",
    "local_feedback": "A saved choice breaks a tie between the same built-in skills.",
    "package_trigger": "A validated local package matched the request.",
    "task_intent": "The requested action takes priority over its subject.",
}


def evidence(reason, matches):
    words = matches[0]["words"] if matches else 0
    score = {"explicit_id": 100, "display_name": 95, "intent": 90, "preferred_option": 95, "comparison": 90, "task_intent": 90,
             "preferred_tie": 85, "local_feedback": 75, "first_mention": 50,
             "package_trigger": 80, "phrase_length": 85 if words > 1 else 65}.get(reason, 0)
    return {"score": score, "band": "high" if score >= 80 else "medium" if score >= 60 else
            "low" if score else "abstain", "method": "rule_strength"}


def plain(path):
    return not path.is_symlink() and not getattr(path.lstat(), "st_file_attributes", 0) & 1024


def discover(root):
    """Read only immediate package directories under an explicitly chosen collection."""
    import studio

    root = Path(root)
    if not plain(root) or not root.is_dir():
        raise ValueError("Choose a plain collection directory")
    folders = []
    for index, path in enumerate(root.iterdir()):
        if index >= 256:
            raise ValueError("Collection exceeds 256 entries")
        if not plain(path):
            raise ValueError("Linked collection entry")
        if path.is_dir() and (path / "skill.json").exists():
            folders.append(path)
            if len(folders) > 24:
                raise ValueError("Maximum 24 packages")
    if not folders:
        raise ValueError("No package subdirectories found")
    return studio.load(sorted(folders))


def read_preferences(path, owners):
    if path.is_symlink():
        raise ValueError("Linked profile")
    if not path.exists():
        return {}
    if not plain(path) or not path.is_file() or path.stat().st_size > 65536:
        raise ValueError("Invalid profile file")
    data = json.loads(path.read_bytes())
    if not isinstance(data, dict) or set(data) != {"nein_feedback_v1"}:
        raise ValueError("Unexpected profile format")
    values = data["nein_feedback_v1"]
    if not isinstance(values, dict):
        raise ValueError("Invalid preferences")
    for key, choice in values.items():
        ids = key.split("|")
        if len(ids) < 2 or ids != sorted(set(ids)) or not set(ids) <= owners.keys() or choice not in ids:
            raise ValueError("Invalid preference")
    return values


def feedback(folder, owners, tied, learn=None, forget=False):
    root = Path(folder).expanduser()
    path = root / "nein-feedback-v1.json"
    key = "|".join(sorted(tied))
    if root.exists() and (not plain(root) or not root.is_dir()):
        raise ValueError("Use a plain profile directory")
    if learn is None and not forget:
        return read_preferences(path, owners).get(key)
    if len(tied) < 2 or (learn is not None and (learn not in tied or forget)):
        raise ValueError("Feedback requires a tied built-in candidate")
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    lock = root / ".nein-feedback.lock"
    with lock.open("x"):
        pass
    temp = None
    try:
        values = read_preferences(path, owners)
        if forget:
            values.pop(key, None)
        else:
            values[key] = learn
        payload = json.dumps({"nein_feedback_v1": values}, sort_keys=True)
        if len(payload) > 65536:
            raise ValueError("Profile full")
        with tempfile.NamedTemporaryFile(dir=root, delete=False) as stream:
            temp = Path(stream.name)
            stream.write(payload.encode())
        os.replace(temp, path)
        return learn
    finally:
        if temp:
            temp.unlink(missing_ok=True)
        lock.unlink()
