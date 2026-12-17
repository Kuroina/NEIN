"""Map explanation claims to sources checked by the caller."""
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

def run(data):
    indexed = {}
    for row in list_of(data.get("sources", []), 50):
        identifier = short_text(row["id"], 32)
        if identifier in indexed or type(row["checked"]) is not bool:
            raise ValueError("Invalid or repeated source ID.")
        indexed[identifier] = {"url": public_link(row["url"]), "checked": row["checked"]}
    reports = []
    for row in list_of(data["claims"], 20):
        ids = [short_text(x, 32) for x in list_of(row.get("source_ids", []), 10)]
        kind = row["kind"]
        if kind not in ("established", "recent", "specialized", "high_stakes", "interpretation"):
            raise ValueError("Unknown claim kind.")
        verified_links = list(dict.fromkeys(indexed[x]["url"] for x in ids if x in indexed and indexed[x]["checked"]))
        needs_check = kind in ("recent", "specialized", "high_stakes") and not verified_links
        reports.append({"claim": short_text(row["claim"], 500), "kind": kind,
                        "checked_source_links": verified_links,
                        "source_ids_missing_or_unchecked": [x for x in ids if x not in indexed or not indexed[x]["checked"]],
                        "needs_source": needs_check})
    if not reports:
        raise ValueError("Supply at least one claim.")
    return {"claims": reports, "check": "Source mapping only. Assess actual claim support separately."}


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
