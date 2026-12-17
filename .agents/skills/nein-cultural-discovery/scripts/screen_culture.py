"""Screen cultural recommendations by format, evidence, region and spoiler preference."""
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
    wanted = short_text(data["format"]).casefold()
    region = short_text(data["region"], 32).casefold() if data.get("region") else None
    spoiled = data.get("allow_spoilers", False)
    if type(spoiled) is not bool:
        raise ValueError("Spoiler setting must be boolean.")
    matches = []
    seen = set()
    for row in list_of(data["items"], 50):
        name = short_text(row["title"])
        format_name = short_text(row["format"]).casefold()
        regions = {short_text(x, 32).casefold() for x in list_of(row.get("regions", []), 40)}
        url = public_link(row["source"])
        excerpt_spoiler = row.get("excerpt_spoiler", False)
        source_checked = row["source_checked"]
        if type(excerpt_spoiler) is not bool or type(source_checked) is not bool:
            raise ValueError("Expected boolean evidence and spoiler flags.")
        if wanted != format_name or (excerpt_spoiler and not spoiled) or name.casefold() in seen:
            continue
        seen.add(name.casefold())
        coverage = "unverified"
        if region is not None and regions and source_checked:
            coverage = "listed_for_region" if region in regions else "region_not_listed"
        matches.append({"title": name, "format": format_name, "availability": coverage,
                        "source": url, "source_checked": source_checked})
    return {"results": matches, "notes": "Order follows the supplied preference. Region availability is source-dependent."}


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
