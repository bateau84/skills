"""Check selected Markdown prose for narrow, actionable reference problems.

Exit 0 for clean or advisory results, 1 for an error in current rules and
2 for invalid input. The check handles prose paragraphs and simple list items.
"""

import argparse
import re
import sys
from pathlib import Path

# Detect short-lived question handles with an explicit reply. An arbitrary ID
# or a protocol value by itself is insufficient evidence of a lost decision.
REPLY = re.compile(r"(?:Q|N)[-‐‑–]\d+\s*[:=]\s*(?:option\s+)?[A-Z]\b", re.I)
FIELD_REPLY = re.compile(r"[A-Z]{1,6}-\d+[a-z]?\s*[:=]\s*(?:option\s+)?[A-Z]", re.I)
APPLY_REPLY = re.compile(r"(?:for|when|if)\b[^:;.!?=]+?\bapply\s+(" + REPLY.pattern + r")", re.I)
FIELD = re.compile(r"^(?:decision|resolution|selected option)\s*:\s*", re.I)
REVISION = re.compile(r"(?:commit\s+[a-f\d]{7,64}|(?:PR|review)\s+#\d+)", re.I)
CODE = re.compile(r"[A-Z][A-Z\d]*(?:-?\d+)(?:[-.][A-Z\d]+)*")
LINK = re.compile(r"\[([^]\n]+)\]\([^()\n]+\)")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
HEADING = re.compile(r"^ {0,3}(#{1,6})\s+(.+?)\s*#*\s*$")
LIST = re.compile(r"^ {0,3}(?:[-*+]|\d+[.)])\s+")
# Limit these exceptions to entire, explicitly named Markdown sections.
RECORD_SECTIONS = {"history", "change history", "changelog", "sources", "provenance",
                   "derived from", "references", "examples", "example"}


def paragraphs(content):
    """Yield visible prose blocks. Keep wrapped explanations with their lead line."""
    lines = content.splitlines()
    start = 0
    if lines and lines[0].strip() == "---":
        for position, line in enumerate(lines[1:], 1):
            if line.strip() in {"---", "..."}:
                start = position + 1
                break
    fence = ""
    excluded_level = 0
    block = []
    for number, line in enumerate(lines[start:], start + 1):
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + "{" + str(len(fence)) + r",}\s*", line):
                fence = ""
            continue
        marker = FENCE.match(line)
        heading = HEADING.match(line)
        item = LIST.match(line)
        boundary = marker or heading or item or not line.strip()
        if boundary and block:
            yield block[0][0], " ".join(text.strip() for _, text in block)
            block = []
        if marker:
            fence = marker[1]
        elif heading:
            level = len(heading[1])
            if excluded_level and level <= excluded_level:
                excluded_level = 0
            if not excluded_level and heading[2].casefold() in RECORD_SECTIONS:
                excluded_level = level
        elif line.strip() and not excluded_level:
            if item:
                line = line[item.end():]
            elif not block and (line.startswith(("    ", "\t")) or line.lstrip().startswith((">", "|"))):
                continue
            block.append((number, line))
    if block:
        yield block[0][0], " ".join(text.strip() for _, text in block)


def finding(paragraph, current):
    if re.fullmatch(r"`[^`]+`[.]?", paragraph.strip()):
        return None
    text = LINK.sub(r"\1", paragraph)
    text = text.replace("**", "").replace("`", "").strip().rstrip(".")
    decision_field = FIELD.match(text)
    value = text[decision_field.end():] if decision_field else text
    field_choice = decision_field and (
        FIELD_REPLY.fullmatch(value) or re.fullmatch(r"(?:option\s+)?[A-Z]", value, re.I)
    )
    if REPLY.fullmatch(value) or APPLY_REPLY.fullmatch(value) or field_choice:
        return ("error" if current else "warning", "Write out the selected action and its conditions.")
    if decision_field and REVISION.fullmatch(value):
        return ("error" if current else "warning", "State the decision. Keep its source in the record.")
    if REPLY.search(text):
        return ("warning", "Check that a reader can recover the choice without the reply letter.")
    if CODE.fullmatch(value) or any(CODE.fullmatch(label) for label in LINK.findall(paragraph)):
        return ("warning", "Add a descriptive name for the reference.")
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--current", nargs="+", type=Path, default=[], metavar="FILE",
                        help="files that state current rules")
    parser.add_argument("--record", nargs="+", type=Path, default=[], metavar="FILE",
                        help="historical records (advisory findings only)")
    args = parser.parse_args()
    if not args.current and not args.record:
        parser.error("provide --current or --record with at least one file")
    errors = False
    for current, paths in ((True, args.current), (False, args.record)):
        for path in paths:
            try:
                content = path.read_text(encoding="utf-8")
            except (OSError, UnicodeError) as exc:
                print(f"{path}: {exc}", file=sys.stderr)
                return 2
            for number, paragraph in paragraphs(content):
                result = finding(paragraph, current)
                if result:
                    severity, message = result
                    print(f"{path}:{number}: {severity}: {message}")
                    errors |= severity == "error"
    return int(errors)


if __name__ == "__main__":
    sys.exit(main())
