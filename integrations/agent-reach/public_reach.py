"""Credential-free interface for the pinned public portions of Agent Reach."""
import argparse
import json
import re
from pathlib import Path
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, str(Path(__file__).resolve().parent / "upstream"))
from agent_reach import __version__
from agent_reach.channels import v2ex
from agent_reach.channels.github import GitHubChannel
from agent_reach.runtime.result import NOT_FOUND, ReachError

GITHUB = "api.github.com"
V2EX = "www.v2ex.com"
SLUG = r"[A-Za-z0-9][A-Za-z0-9_.-]{0,99}"
REPO = re.compile(rf"([A-Za-z0-9][A-Za-z0-9-]{{0,38}})/({SLUG})")
RESPONSE_LIMIT = 1048576


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def public_get(url, allowed_host, accept, timeout):
    parsed = urllib.parse.urlsplit(url)
    if (parsed.scheme != "https" or parsed.netloc != allowed_host
            or parsed.username or parsed.password):
        raise ValueError("Unexpected endpoint.")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    request = urllib.request.Request(url, headers={"User-Agent": "NEIN/1.4 Agent-Reach-public", "Accept": accept})
    with opener.open(request, timeout=timeout) as response:
        data = response.read(RESPONSE_LIMIT + 1)
    if len(data) > RESPONSE_LIMIT:
        raise ValueError("Public response exceeded 1 MiB.")
    return data


def github_get(path, timeout, accept="application/vnd.github+json"):
    try:
        return public_get("https://" + GITHUB + path, GITHUB, accept, min(12, timeout))
    except urllib.error.HTTPError as error:
        if error.code == 404:
            raise ReachError(NOT_FOUND, "Public GitHub response was 404.") from None
        raise


def v2ex_get(url):
    return json.loads(public_get(url, V2EX, "application/json", 12))


def route(job, query, limit):
    if job == "github-read":
        if not REPO.fullmatch(query) or query.endswith((".", ".git")):
            raise ValueError("Supply a public owner/repository name.")
        # Use the original parser and item formatter without its credential discovery.
        return GitHubChannel._read(github_get, query, 20)
    if job == "github-search":
        if not 1 <= len(query) <= 160 or any(ord(ch) < 32 for ch in query):
            raise ValueError("Expected a short public query.")
        return GitHubChannel._search(github_get, query + " is:public", limit, 12)
    if job == "v2ex-hot":
        v2ex._get_json = v2ex_get   # Replace optional curl/proxy fallback with the restricted HTTP client.
        return v2ex.V2EXChannel()._api_hot(limit=limit, timeout=12)
    if not re.fullmatch(r"[1-9][0-9]{0,10}", query):
        raise ValueError("Expected an existing numeric public V2EX topic ID.")
    v2ex._get_json = v2ex_get
    return v2ex.V2EXChannel()._api_read(target=query, timeout=12)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", choices=("github-read", "github-search", "v2ex-hot", "v2ex-read", "doctor"))
    parser.add_argument("query", nargs="?", default="")
    parser.add_argument("--limit", type=int, choices=range(1, 11), default=4)
    args = parser.parse_args()
    if args.job == "doctor":
        print(json.dumps({"upstream_version": __version__, "scope": "public HTTPS without credentials",
                          "channels": ["github", "v2ex"], "test": "local imports only"}))
        return 0
    try:
        raw = route(args.job, args.query, args.limit)
        items = [{**{key: item.get(key) for key in ("title","url","author","published_at")},
                  "text": str(item.get("text") or "")[:4500]} for item in raw[:args.limit]]
        print(json.dumps({"ok": bool(items), "upstream_version": __version__,
                          "operation": args.job, "items": items}, ensure_ascii=True))
        return 0 if items else 3
    except urllib.error.HTTPError as error:
        print(json.dumps({"ok": False, "operation": args.job, "http_status": error.code}))
    except ReachError as error:
        print(json.dumps({"ok": False, "operation": args.job, "error": error.code}))
    except (OSError, ValueError, KeyError, TypeError):
        print(json.dumps({"ok": False, "operation": args.job, "error": "transport_or_invalid_input"}))
    return 2


if __name__ == "__main__":
    sys.exit(main())
