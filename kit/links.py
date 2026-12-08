#!/usr/bin/env python3
"""Where each optional key comes from, and who to ask for help. Every link is in kit/links.json.

    python3 -m kit.links                  every tool: what it does, where to sign up, where its key is made
    python3 -m kit.links apify            one tool, with the steps to its key (a key name works too: APIFY_TOKEN)
    python3 -m kit.links open apify       open its sign-up page in the browser
    python3 -m kit.links open apify --key open the page where the key is made, for someone who has an account
    python3 -m kit.links help             the consulting offer: help with setup, or a custom pipeline

Some sign-up links are referral links, which pay the kit's author a commission. Anything here that prints or opens
one also prints the sentence that says so. The links are for a person signing up: the kit's own calls to these
services go to their plain API addresses, and nothing here runs unless it is asked to.

It uses only the standard library and runs on Python 3.9, because bin/doctor.py reads it with the Python that comes
with a Mac, before the kit's own environment exists.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

PATH = Path(__file__).resolve().with_name("links.json")


def load(path: Path = PATH) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def find(name: str, data: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
    """The tool with this name, id or key name, in any case."""
    wanted = name.strip().lower()
    for tool in (data or load())["tools"]:
        if wanted in [tool["id"], tool["name"].lower(), *(key.lower() for key in tool["keys"])]:
            return tool
    return None


def for_keys(keys: Sequence[str], data: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    """The tools these keys belong to, in the order of the keys. A key no tool has is left out."""
    data = data or load()
    found: List[Dict[str, Any]] = []
    for key in keys:
        tool = find(key, data)
        if tool and tool not in found:
            found.append(tool)
    return found


def sign_up_lines(keys: Sequence[str], data: Optional[Dict[str, Any]] = None) -> List[str]:
    """One line for each tool with its sign-up page, then the referral sentence when one of them is a referral link."""
    data = data or load()
    tools = for_keys(keys, data)
    if not tools:
        return []
    width = max(len(tool["name"]) for tool in tools)
    lines = [f"  {tool['name']:<{width}}  {tool['sign_up']}" for tool in tools]
    if any(tool["referral"] for tool in tools):
        lines.append(data["referral_note"])
    return lines


def describe(tool: Dict[str, Any], data: Dict[str, Any]) -> str:
    lines = [
        f"{tool['name']} {tool['for']}.",
        tool["plan"],
        f"Sign up: {tool['sign_up']}" + (" (referral link)" if tool["referral"] else ""),
        f"The key: {tool['key_page']}",
        tool["key_steps"],
        f"It goes in .env, after {' or '.join(key + '=' for key in tool['keys'])}",
    ]
    if tool["referral"]:
        lines.append(data["referral_note"])
    return "\n".join(lines)


def overview(data: Dict[str, Any]) -> str:
    parts = ["Every tool here is optional. Keys go in .env."]
    for tool in data["tools"]:
        parts.append(
            f"{tool['name']} ({', '.join(tool['keys'])}) {tool['for']}.\n"
            f"  sign up  {tool['sign_up']}\n"
            f"  the key  {tool['key_page']}"
        )
    parts.append(data["referral_note"])
    parts.append(help_text(data))
    return "\n\n".join(parts)


def help_text(data: Dict[str, Any]) -> str:
    offer = data["help"]
    return f"{offer['offer']}\n  {offer['site']}"


def open_page(url: str) -> bool:
    """Open a page in the default browser. False when this computer has no way to."""
    try:
        return subprocess.run(["/usr/bin/open", url], capture_output=True, timeout=20).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python3 -m kit.links", description="Where each optional key comes from, and who to ask for help."
    )
    parser.add_argument("words", nargs="*", metavar="tool", help="a tool or key name, open <tool>, or help")
    parser.add_argument("--key", action="store_true", help="with open: the page where the key is made")
    args = parser.parse_args(argv)
    data = load()
    words = list(args.words)
    opening = bool(words) and words[0].lower() == "open"
    if opening:
        words = words[1:]
    if args.key and not opening:
        parser.error("--key goes with open, as in: open apify --key")

    if not words and not opening:
        print(overview(data))
        return 0
    if len(words) == 1 and words[0].lower() == "help":
        print(help_text(data))
        return 0 if not opening or open_page(data["help"]["site"]) else 1
    tool = find(words[0], data) if len(words) == 1 else None
    if tool is None:
        names = ", ".join(entry["id"] for entry in data["tools"])
        print(f"Name one of these tools: {names}.")
        return 1
    if not opening:
        print(describe(tool, data))
        return 0

    url = tool["key_page"] if args.key else tool["sign_up"]
    opened = open_page(url)
    print(f"Opened {url}" if opened else f"The browser did not open. The page is {url}")
    if args.key:
        print(tool["key_steps"])
    elif tool["referral"]:
        print(data["referral_note"])
    return 0 if opened else 1


if __name__ == "__main__":
    sys.exit(main())
