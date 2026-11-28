"""Check lesson files changed in a pull request.

Usage: python check_lessons.py <pr-author> <file> [<file> ...]
Exit code 1 if any problem is found. Writes a Markdown report to
$GITHUB_STEP_SUMMARY when it is set.
"""
import os
import pathlib
import re
import sys

REQUIRED_META = ["engineer", "department", "area", "date"]
REQUIRED_SECTIONS = ["Problem", "What failed", "What worked", "How it was checked"]

CLIENT_DATA = {
    "email": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"),
    "phone number": re.compile(r"(\+966|00966|\b05)\d[\d\s-]{6,}"),
    "amount": re.compile(r"\d[\d,.]*\s*(SAR|USD|EGP|ريال|ر\.س|جنيه)", re.I),
    "file path": re.compile(r"\b[A-Z]:\\|/Shared ?drives/", re.I),
}


def parse(text: str):
    meta, body = {}, text
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        body = m.group(2)
    sections, current = {}, None
    for line in body.splitlines():
        h = re.match(r"^##\s+(.+?)\s*$", line)
        if h:
            current = h.group(1)
            sections[current] = ""
        elif current:
            sections[current] += line + "\n"
    return meta, sections


def check_file(author: str, path: str) -> list[str]:
    problems = []
    parts = pathlib.PurePosixPath(path).parts
    if len(parts) < 3 or parts[0] != "lessons":
        return [f"file is outside `lessons/`"]
    if parts[1] != author:
        problems.append(f"file is in `lessons/{parts[1]}/`, not in your folder `lessons/{author}/`")

    p = pathlib.Path(path)
    if not p.exists():
        return problems  # deleted file: only the folder rule applies
    text = p.read_text(encoding="utf-8")
    meta, sections = parse(text)

    for k in REQUIRED_META:
        if not meta.get(k):
            problems.append(f"missing field `{k}`")
    if meta.get("engineer") and meta["engineer"] != author:
        problems.append(f"`engineer: {meta['engineer']}` does not match the pull request author `{author}`")
    for s in REQUIRED_SECTIONS:
        if not sections.get(s, "").strip():
            problems.append(f"section `{s}` is empty or missing")
    for label, rx in CLIENT_DATA.items():
        if rx.search(text):
            problems.append(f"possible client data: {label}")
    return problems


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    author, files = sys.argv[1], [f for f in sys.argv[2:] if f.strip()]
    report = [f"## Lesson check for `{author}`", ""]
    failed = False
    if not files:
        report.append("No lesson files changed.")
    for f in files:
        probs = check_file(author, f)
        if probs:
            failed = True
            report.append(f"❌ `{f}`")
            report += [f"  - {x}" for x in probs]
        else:
            report.append(f"✅ `{f}`")
    out = "\n".join(report)
    print(out)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write(out + "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
