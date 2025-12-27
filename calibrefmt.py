#!/usr/bin/env python3
"""CLI for normalize timestamps and normalize quotes in Calibre export files."""

from __future__ import annotations

import argparse
import logging
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Match, Optional, Tuple

LOG_FORMAT = "[TRACE] %(message)s"
# Default level is WARNING so informational logs are only shown when verbose flag is set.
logging.basicConfig(stream=sys.stdout, level=logging.WARNING, format=LOG_FORMAT)
logger = logging.getLogger(__name__)

LINK_PATTERN = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
SPECIAL_QUOTES = ("“", "”", "‘", "’")
QUOTE_TRANSLATIONS = str.maketrans(
    {
        "“": '"',
        "”": '"',
        "‘": "'",
        "’": "'",
    }
)
TIMESTAMP_REGEX = re.compile(
    r"^\s*\d{1,2}/\d{1,2}/\d{2}\s+\d{1,2}:\d{2}\s*[AP]M\s*$", re.IGNORECASE
)


def normalize_timestamp(alt_text: str) -> Optional[str]:
    cleaned = alt_text.replace("\u202f", " ").replace("\u00a0", " ").strip()
    if not TIMESTAMP_REGEX.fullmatch(cleaned):
        return None

    try:
        parsed = datetime.strptime(cleaned, "%m/%d/%y %I:%M %p")
    except ValueError:
        return None

    return parsed.strftime("%Y%m%dT%H%M%S")


def replace_link(match: Match[str]) -> str:
    alt_text, url = match.group(1), match.group(2)
    normalized = normalize_timestamp(alt_text)
    if normalized is None:
        return match.group(0)

    logger.info("Normalized link timestamp '%s' → '%s'", alt_text, normalized)
    return f"[{normalized}]({url})"


def normalize_quotes(text: str) -> Tuple[str, int]:
    total_quotes = sum(text.count(char) for char in SPECIAL_QUOTES)
    if total_quotes == 0:
        return text, 0

    translated = text.translate(QUOTE_TRANSLATIONS)
    logger.info("Normalized %d curly quote(s) to straight equivalents", total_quotes)
    return translated, total_quotes


def bulletize_sections(text: str) -> Tuple[str, int]:
    lines = text.splitlines()
    processed: list[str] = []
    after_link = False
    bullet_changes = 0

    for line in lines:
        stripped = line.strip()
        if after_link:
            if stripped == "---":
                after_link = False
                processed.append(line)
                continue
            if not stripped:
                processed.append(line)
                continue
            if stripped.startswith("-"):
                processed.append(line)
                continue

            processed.append(f"- {stripped}")
            bullet_changes += 1
            continue

        processed.append(line)
        if LINK_PATTERN.search(stripped):
            after_link = True

    output = "\n".join(processed)
    if text.endswith("\n"):
        output += "\n"

    if bullet_changes > 0:
        logger.info("Bulletized %d line(s) after links", bullet_changes)

    return output, bullet_changes


def transform_content(content: str) -> Tuple[str, int, int, int]:
    link_changes = 0

    def _replacer(match: Match[str]) -> str:
        nonlocal link_changes
        result = replace_link(match)
        if result != match.group(0):
            link_changes += 1
        return result

    with_links = LINK_PATTERN.sub(_replacer, content)
    text_with_quotes, quote_changes = normalize_quotes(with_links)
    final_text, bullet_changes = bulletize_sections(text_with_quotes)
    return final_text, link_changes, quote_changes, bullet_changes


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Normalize Calibre export timestamps and quotes"
    )
    parser.add_argument(
        "input_file", type=Path, help="Markdown file exported from Calibre"
    )
    parser.add_argument(
        "-d",
        "--dry-run",
        action="store_true",
        help="Print the transformed file without modifying the input",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Show informational logs",
    )

    args = parser.parse_args()

    # Show INFO logs when verbose flag is provided
    if args.verbose:
        logging.getLogger().setLevel(logging.INFO)
    input_path = args.input_file

    if not input_path.exists():
        logger.error("File not found: %s", input_path)
        sys.exit(1)

    logger.info("Reading %s", input_path)
    original = input_path.read_text(encoding="utf-8")
    transformed, link_changes, quote_changes, bullet_changes = transform_content(
        original
    )

    if args.dry_run:
        logger.info(
            "Dry run: %d link edits, %d quote edits, %d bullet edits detected",
            link_changes,
            quote_changes,
            bullet_changes,
        )
        sys.stdout.write(transformed)
        return

    if transformed == original:
        logger.info("No changes detected for %s", input_path)
        return

    input_path.write_text(transformed, encoding="utf-8")
    logger.info(
        "Saved %s (%d link edits, %d quote edits, %d bullet edits)",
        input_path,
        link_changes,
        quote_changes,
        bullet_changes,
    )


if __name__ == "__main__":
    main()
