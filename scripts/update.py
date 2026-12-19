"""Prepare a gotab formula update from a published stable release."""

import hashlib
import json
import os
from pathlib import Path
import re
import sys
from urllib.request import urlopen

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


def discover(text):
    with urlopen(f"https://api.github.com/repos/{REPO}/releases/latest", timeout=30) as resp:
        release = json.load(resp)
    tag = release["tag_name"]
    if release["draft"] or release["prerelease"] or not release["published_at"]:
        raise ValueError("Expected a published stable release")
    if (*version(tag), 1) <= current(text):
        print("No newer stable release")
        return
    if "checksums.txt" not in {asset["name"] for asset in release["assets"]}:
        raise ValueError("Release assets are incomplete")
    with urlopen(source(tag), timeout=60) as resp:
        digest = hashlib.sha256(resp.read()).hexdigest()
    update(text, tag, digest)
    print(f"Candidate: {tag} ({digest})")
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        print(f"tag={tag}\ndigest={digest}", file=output)


if __name__ == "__main__":
    formula = FORMULA.read_text()
    if sys.argv[1:] == ["discover"]:
        discover(formula)
    elif len(sys.argv) == 4 and sys.argv[1] == "apply":
        FORMULA.write_text(update(formula, sys.argv[2], sys.argv[3]))
    else:
        sys.exit("Usage: update.py discover | apply TAG SHA256")
