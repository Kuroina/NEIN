"""Compare everyday resources with explicit platform, budget and evidence criteria."""
from datetime import date
from decimal import Decimal
import json
import re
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

def money(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,2})?", value):
        raise ValueError("Use a nonnegative decimal amount as a string.")
    return Decimal(value)


def currency(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Z]{3}", value):
        raise ValueError("Use a three-letter currency code.")
    return value


def run(data):
    as_of = day(data["as_of"])
    platform = short_text(data["platform"], 48).casefold()
    required = {short_text(x, 64).casefold() for x in list_of(data.get("required", []), 30)}
    limit_row = data.get("budget")
    budget = money(limit_row["amount"]) if limit_row is not None else None
    budget_currency = currency(limit_row["currency"]) if limit_row is not None else None
    desired_period = limit_row.get("period", "one_time") if limit_row is not None else None
    periods = ("one_time", "monthly", "annual")
    if desired_period is not None and desired_period not in periods:
        raise ValueError("Unknown price period.")
    results = []
    for row in list_of(data["items"], 40):
        name, url = short_text(row["name"]), public_link(row["source"])
        platforms = {short_text(x, 48).casefold() for x in list_of(row["platforms"], 20)}
        features = {short_text(x, 64).casefold() for x in list_of(row.get("features", []), 40)}
        checked = day(row["checked"])
        if checked > as_of:
            raise ValueError("Source check date is in the future.")
        missing = sorted(required - features)
        price = row.get("price")
        price_status = "budget_not_requested" if budget is None else "price_unverified"
        if price is not None:
            amount, code = money(price["amount"]), currency(price["currency"])
            period = price.get("period", "one_time")
            if period not in periods:
                raise ValueError("Unknown price period.")
            if budget is not None:
                if (as_of - checked).days > 30:
                    price_status = "check_price_again"
                elif code != budget_currency or (amount != 0 and period != desired_period):
                    price_status = "price_not_comparable"
                else:
                    price_status = "within_budget" if amount <= budget else "above_budget"
        results.append({"name": name, "source": url, "checked": str(checked),
                        "platform_confirmed": platform in platforms, "features_not_confirmed": missing,
                        "price_status": price_status})
    return {"options": results, "notes": "Unknown features or prices stay explicit. Values are supplied by the caller."}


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
