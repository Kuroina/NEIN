"""Check dates and comparable measured signals for a trend brief."""

from datetime import date, timedelta
import json
import math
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


def finite_nonnegative(value):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError("Expected a finite, nonnegative measurement.")
    return value


def run(data):
    as_of = day(data["as_of"])
    days = data["window_days"]
    if type(days) is not int or not 1 <= days <= 365:
        raise ValueError("Invalid window length.")
    current_start = as_of - timedelta(days=days - 1)
    previous_end = current_start - timedelta(days=1)
    previous_start = previous_end - timedelta(days=days - 1)
    results = []
    for row in list_of(data.get("sources", []), 50):
        title = short_text(row["title"])
        published = day(row["published"])
        event = day(row["event"]) if row.get("event") else None
        kind = row["kind"]
        if kind not in ("primary", "secondary", "community"):
            raise ValueError("Unknown source kind.")
        if published > as_of or (event is not None and event > as_of):
            timing = "future_or_scheduled"
        elif event is None:
            timing = "event_date_unknown"
        elif event < current_start:
            timing = "event_outside_current_window"
        else:
            timing = "event_inside_current_window"
        results.append({"title": title, "url": public_link(row["url"]), "kind": kind,
                        "published": str(published), "event": str(event) if event else None,
                        "published_in_window": current_start <= published <= as_of,
                        "event_status": timing})
    metrics = []
    for row in list_of(data.get("comparisons", []), 25):
        measure = short_text(row["metric"])
        windows = ((current_start, as_of), (previous_start, previous_end))
        current, previous = row["current"], row["previous"]
        dates_match = all((day(period["start"]), day(period["end"])) == expected
                          for period, expected in zip((current, previous), windows))
        keys = ("unit", "region", "method", "population")
        same_definition = all(short_text(current[key]) == short_text(previous[key]) for key in keys)
        recent, prior = finite_nonnegative(current["value"]), finite_nonnegative(previous["value"])
        link = public_link(row["url"])
        comparable = dates_match and same_definition
        delta = recent - prior if comparable else None
        relative = delta / prior if comparable and prior else None
        if relative is not None and not math.isfinite(relative):
            relative = None
        metrics.append({"metric": measure, "url": link, "comparable": comparable, "change": delta,
                        "relative_change": relative, "from_zero": comparable and prior == 0 < recent})
    increasing = any(x["comparable"] and x["change"] > 0 for x in metrics)
    return {"current": {"start": str(current_start), "end": str(as_of)},
            "previous": {"start": str(previous_start), "end": str(previous_end)},
            "sources": results, "comparisons": metrics,
            "quantitative_signal": "increase_in_some_comparable_series" if increasing else "no_comparable_increase_shown",
            "interpretation": "Check independent coverage before calling a signal a broad trend."}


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
