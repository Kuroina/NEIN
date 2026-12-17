"""Select varied Daily Knowledge entries from checked sources and visible history."""

from datetime import date, timedelta
import json
import sys
from urllib.parse import parse_qsl, urlsplit


def public_link(value):
    if (not isinstance(value, str) or not 1 <= len(value) <= 2048
            or any(character.isspace() or ord(character) < 32 for character in value)):
        raise ValueError("Invalid source URL.")
    url = urlsplit(value)
    if url.scheme != "https" or not url.hostname or url.username or url.password:
        raise ValueError("Expected a public HTTPS URL.")
    hostname = url.hostname.lower().rstrip(".")
    if "." not in hostname or hostname.endswith((".local", ".internal", ".lan")) or hostname.replace(".", "").isdigit():
        raise ValueError("Expected a cited public URL.")
    for key, _ in parse_qsl(url.query):
        normalized = key.casefold().replace("-", "_")
        if normalized in {"key", "token", "access_token", "apikey", "api_key", "signature", "password", "x_amz_signature"}:
            raise ValueError("Credential-like source URL.")
    return value


def short_text(value, limit=240):
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= limit:
        raise ValueError("Expected bounded nonempty text.")
    return value.strip()


def list_of(value, maximum):
    if not isinstance(value, list) or len(value) > maximum:
        raise ValueError("Expected a bounded list.")
    return value

def day(value):
    if not isinstance(value, str) or len(value) != 10:
        raise ValueError("Expected YYYY-MM-DD.")
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError("Use ISO calendar dates.")
    return parsed


def run(data):
    today = day(data["as_of"])
    candidates = list_of(data["candidates"], 50)
    previous = list_of(data.get("history", []), 100)
    if type(data.get("include_recall", False)) is not bool:
        raise ValueError("Recall must be a boolean.")
    recent_topics = set()
    past_by_category = {}
    for row in previous:
        when = day(row["date"])
        if when > today:
            raise ValueError("Future entries cannot be in completed history.")
        recent_topics.add(short_text(row["topic_id"]).casefold())
        category = short_text(row["category"]).casefold()
        past_by_category[category] = max(when, past_by_category.get(category, date.min))
    usable = []
    for row in candidates:
        topic = short_text(row["topic_id"])
        category = short_text(row["category"])
        title = short_text(row["title"])
        url = public_link(row["source"])
        published = day(row["published"]) if row.get("published") else None
        verified = row["source_checked"]
        if type(verified) is not bool:
            raise ValueError("Source check must be boolean.")
        if verified and (published is None or published <= today) and topic.casefold() not in recent_topics:
            usable.append((past_by_category.get(category.casefold(), date.min),
                           {"topic_id": topic, "category": category, "title": title, "source": url,
                            "published": str(published) if published else None}))
    selected = min(usable, key=lambda item: item[0])[1] if usable else None
    recall_dates = []
    if selected and data.get("include_recall"):
        recall_dates = [str(today + timedelta(days=n)) for n in (1, 3, 7)]
    return {"chosen": selected, "recall_dates": recall_dates,
            "status": "chosen" if selected else "need_another_checked_source"}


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
