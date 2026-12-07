#!/usr/bin/env python3
"""Check a single UTF-8 SRT file."""
import argparse
from pathlib import Path
import re
import sys


STAMP = r"-?[0-9]{2,}:[0-5][0-9]:[0-5][0-9],[0-9]{3}"
TIMING = re.compile(rf"^[ \t]*({STAMP})[ \t]+-->[ \t]+({STAMP})[ \t]*$")
MARKUP = re.compile(r"</?[a-zA-Z][^<>]*>")


def milliseconds(stamp):
    hours, minutes, seconds, fraction = map(int, re.split("[:,]", stamp.lstrip("-")))
    value = ((hours * 60 + minutes) * 60 + seconds) * 1000 + fraction
    return -value if stamp.startswith("-") else value


def check(data, width):
    try:
        lines = data.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    except UnicodeDecodeError:
        return [(1, "ENCODING")]

    findings, ranges = [], []
    position, cue_count = 0, 0
    while position < len(lines):
        if not lines[position].strip():
            position += 1
            continue
        end = position + 1
        while end < len(lines) and lines[end].strip():
            end += 1
        cue_count += 1
        if not re.fullmatch(r"[0-9]+", lines[position].strip()) or lines[position].strip().lstrip("0") != str(cue_count):
            findings.append((position + 1, "NUMBER"))
        match = TIMING.fullmatch(lines[position + 1]) if end > position + 1 else None
        if not match:
            findings.append((position + 1, "TIMESTAMP"))
        else:
            try:
                start, stop = map(milliseconds, match.groups())
            except ValueError:
                findings.append((position + 2, "TIMESTAMP"))
            else:
                if any(stamp.startswith("-") for stamp in match.groups()):
                    findings.append((position + 2, "NEGATIVE"))
                elif stop <= start:
                    findings.append((position + 2, "REVERSED"))
                else:
                    ranges.append((start, stop, position + 2))
        if end <= position + 2:
            findings.append((position + 1, "EMPTY_CUE"))
        for row in range(position + 2, end):
            if "-->" in lines[row]:
                findings.append((row + 1, "UNEXPECTED_TIMING"))
            if len(MARKUP.sub("", lines[row]).strip()) > width:
                findings.append((row + 1, "WIDTH"))
        position = end

    active_end = None
    for start, end, line in sorted(ranges):
        if active_end is not None and start < active_end:
            findings.append((line, "OVERLAP"))
        active_end = end if active_end is None else max(active_end, end)
    return sorted(findings) if cue_count else [(1, "EMPTY")]


def main(argv=None):
    class Parser(argparse.ArgumentParser):
        def error(self, message):
            self.exit(1, f"{self.prog}: {message}\n")

    parser = Parser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--width", type=int, default=42)
    args = parser.parse_args(argv)
    if args.width < 1 or args.file.suffix.lower() != ".srt":
        parser.error("provide a .srt file and a positive line width")
    try:
        findings = check(args.file.read_bytes(), args.width)
    except OSError as error:
        print(error, file=sys.stderr)
        return 1
    for line, finding in findings:
        print(f"{args.file.name}:{line}: {finding}")
    print(f"{args.file.name}: {len(findings)} finding(s)")
    return 2 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
