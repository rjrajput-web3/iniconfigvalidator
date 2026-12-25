#!/usr/bin/env python3
"""Validate an INI config file without printing its values.

Reports section and key counts, duplicate sections, duplicate keys,
empty values, and malformed lines (by line number only). Values are
never printed, so it is safe to run on config files that hold secrets.

Exit codes: 0 = clean, 1 = problems found, 2 = could not read input.
"""

import argparse
import re
import sys

SECTION_RE = re.compile(r"^\[([^\[\]]+)\]\s*(?:[;#].*)?$")
KEY_RE = re.compile(r"^([^=:\s][^=:]*?)\s*[=:]\s*(.*)$")


def validate(lines):
    sections = []
    seen_sections = set()
    duplicate_sections = []
    keys_by_section = {}
    duplicate_keys = []
    empty_values = 0
    malformed = []
    current = None
    total_keys = 0

    for number, raw in enumerate(lines, start=1):
        line = raw.strip()
        if not line or line.startswith((";", "#")):
            continue
        match = SECTION_RE.match(line)
        if match:
            name = match.group(1).strip()
            if not name:
                malformed.append(number)
                continue
            if name in seen_sections and name not in duplicate_sections:
                duplicate_sections.append(name)
            seen_sections.add(name)
            if name not in keys_by_section:
                sections.append(name)
                keys_by_section[name] = set()
            current = name
            continue
        match = KEY_RE.match(line)
        if match and current is not None:
            key = match.group(1).strip()
            value = match.group(2).strip()
            total_keys += 1
            if key in keys_by_section[current]:
                label = current + "." + key
                if label not in duplicate_keys:
                    duplicate_keys.append(label)
            keys_by_section[current].add(key)
            if not value:
                empty_values += 1
            continue
        malformed.append(number)

    return {
        "sections": sections,
        "total_keys": total_keys,
        "duplicate_sections": duplicate_sections,
        "duplicate_keys": duplicate_keys,
        "empty_values": empty_values,
        "malformed": malformed,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Validate an INI config file without printing its values."
    )
    parser.add_argument("path", help="INI file to check, or - for stdin")
    args = parser.parse_args(argv)

    try:
        if args.path == "-":
            lines = sys.stdin.read().splitlines()
        else:
            with open(args.path, "r", encoding="utf-8") as handle:
                lines = handle.read().splitlines()
    except (OSError, UnicodeDecodeError) as error:
        print("error: cannot read input: " + str(error), file=sys.stderr)
        return 2

    result = validate(lines)
    print("sections: " + str(len(result["sections"])))
    for name in result["sections"]:
        print("  [" + name + "]")
    print("keys: " + str(result["total_keys"]))
    print("empty values: " + str(result["empty_values"]))
    problems = 0
    for name in result["duplicate_sections"]:
        print("duplicate section: [" + name + "]")
        problems += 1
    for label in result["duplicate_keys"]:
        print("duplicate key: " + label)
        problems += 1
    for number in result["malformed"]:
        print("malformed line: " + str(number))
        problems += 1
    if problems:
        print("result: " + str(problems) + " problem(s) found")
        return 1
    print("result: clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
