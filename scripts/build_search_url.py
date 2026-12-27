#!/usr/bin/env python3
"""Format a search URL without making a network request."""
import argparse
import unicodedata
from urllib.parse import quote_plus


def build_2dehands(query: str) -> str:
    if not isinstance(query, str):
        raise TypeError("Search query must be text")
    if any(unicodedata.category(char) == "Cc" for char in query):
        raise ValueError("Search query must not contain control characters")
    query = query.strip()
    if not query:
        raise ValueError("Search query must not be empty")
    if query in {".", ".."}:
        raise ValueError("Search query must not be a URL dot segment")
    return f"https://www.2dehands.be/q/{quote_plus(query)}/"


def main() -> None:
    parser = argparse.ArgumentParser(description="Format a search URL without opening it")
    parser.add_argument("query", help="Search text (quote multiword queries)")
    args = parser.parse_args()
    try:
        print(build_2dehands(args.query))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
