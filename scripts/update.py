"""Prepare a gotab formula update from a published stable release."""

import hashlib
from http.client import IncompleteRead
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

FORMULA = Path("Formula/gotab.rb")
REPO = "Psylar87/gotab"
TAG = r"v(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)"
ARCHIVE = f"https://github.com/{REPO}/archive/"


def version(tag):
    if not re.fullmatch(TAG, tag):
        raise ValueError("Expected a stable vX.Y.Z tag")
    return tuple(map(int, tag[1:].split(".")))


def current(text):
    match = re.search(r'^  url "([^"]+)"$', text, re.M)
    if not match:
        raise ValueError("Missing source URL")
    url = match[1]
    if re.fullmatch(re.escape(ARCHIVE) + r"[a-f0-9]{40}\.tar\.gz", url):
        preview = re.search(r'^  version "([0-9.]+)-pre\.[0-9]+"$', text, re.M)
        if preview:
            return (*version("v" + preview[1]), 0)
    prefix = ARCHIVE + "refs/tags/"
    if not url.startswith(prefix) or not url.endswith(".tar.gz"):
        raise ValueError("Unexpected source URL")
    return (*version(url[len(prefix):-7]), 1)


def source(tag):
    version(tag)
    return f"{ARCHIVE}refs/tags/{tag}.tar.gz"


def update(text, tag, digest):
    if (*version(tag), 1) <= current(text):
        raise ValueError("Expected a newer release")
    if not re.fullmatch("[0-9a-f]{64}", digest):
        raise ValueError("Invalid SHA-256")
    block = r'^  url "[^"\n]+"\n(?:  version "[^"\n]+"\n)?  sha256 "[a-f0-9]{64}"$'
    result, count = re.subn(block, f'  url "{source(tag)}"\n  sha256 "{digest}"', text, flags=re.M)
    if count != 1:
        raise ValueError("Unexpected formula structure")
    return result


def download(request, label, timeout):
    for attempt in range(3):
        try:
            with urlopen(request, timeout=timeout) as resp:
                return resp.read()
        except HTTPError as error:
            error.close()
            headers = error.headers or {}
            retry = headers.get("Retry-After", "")
            limited = (retry or headers.get("X-RateLimit-Remaining") == "0"
                       or "rate limit" in str(error.reason).lower())
            status = f"{label}: HTTP {error.code}"
            if error.code == 429 or (error.code == 403 and limited):
                wait = f"in {retry} seconds" if retry.isdecimal() else "after the limit resets"
                raise RuntimeError(f"{status}: GitHub rate limit reached; rerun {wait}.") from None
            if error.code not in (408, 500, 502, 503, 504) or retry:
                raise RuntimeError(f"{status}; check GitHub access and availability.") from None
        except (URLError, TimeoutError, ConnectionError, IncompleteRead):
            status = f"{label}: network error"
        if attempt == 2:
            raise RuntimeError(f"{status} after 3 attempts; rerun the workflow later.")
        delay = 2 ** (attempt + 1)
        print(f"{status}; retrying in {delay} seconds.", file=sys.stderr)
        time.sleep(delay)


def discover(text):
    request = Request(f"https://api.github.com/repos/{REPO}/releases/latest")
    token = os.getenv("GITHUB_TOKEN")
    if token:
        # Never forward credentials on redirects or to the source archive.
        request.add_unredirected_header("Authorization", f"Bearer {token}")
    elif os.getenv("GITHUB_ACTIONS") == "true":
        raise RuntimeError("Release discovery requires GITHUB_TOKEN in GitHub Actions.")
    release = json.loads(download(request, "GitHub release API", timeout=30))
    tag = release["tag_name"]
    if release["draft"] or release["prerelease"] or not release["published_at"]:
        raise ValueError("Expected a published stable release")
    if (*version(tag), 1) <= current(text):
        print("No newer stable release")
        return
    if "checksums.txt" not in {asset["name"] for asset in release["assets"]}:
        raise ValueError("Release assets are incomplete")
    digest = hashlib.sha256(download(source(tag), "GitHub source archive", timeout=60)).hexdigest()
    update(text, tag, digest)
    print(f"Candidate: {tag} ({digest})")
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        print(f"tag={tag}\ndigest={digest}", file=output)


if __name__ == "__main__":
    formula = FORMULA.read_text()
    if sys.argv[1:] == ["discover"]:
        try:
            discover(formula)
        except RuntimeError as error:
            sys.exit(str(error))
    elif len(sys.argv) == 4 and sys.argv[1] == "apply":
        FORMULA.write_text(update(formula, sys.argv[2], sys.argv[3]))
    else:
        sys.exit("Usage: update.py discover | apply TAG SHA256")
