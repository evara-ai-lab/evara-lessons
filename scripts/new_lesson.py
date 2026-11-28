"""Create a new lesson file in lessons/<github-username>/.

The username comes from the signed-in GitHub CLI account (gh), not from
git config, so it matches the account that will open the pull request.
"""
import argparse
import datetime
import pathlib
import re
import subprocess
import sys

TEMPLATE = """---
engineer: {engineer}
department: {department}
area: {area}
date: {date}
---

## Problem


## What failed


## What worked


## How it was checked

"""


def github_login() -> str:
    try:
        out = subprocess.run(
            ["gh", "api", "user", "--jq", ".login"],
            capture_output=True, text=True, check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        sys.exit("Could not read your GitHub account. Run: gh auth login")
    return out.stdout.strip()


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--department", required=True)
    p.add_argument("--area", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--engineer", help="for testing only; normally read from gh")
    a = p.parse_args()

    engineer = a.engineer or github_login()
    today = datetime.date.today().isoformat()
    slug = re.sub(r"[^a-z0-9]+", "-", a.title.lower()).strip("-") or "lesson"

    folder = pathlib.Path(__file__).resolve().parent.parent / "lessons" / engineer
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{today}-{slug}.md"
    if path.exists():
        sys.exit(f"Already exists: {path}")
    path.write_text(
        TEMPLATE.format(engineer=engineer, department=a.department,
                        area=a.area, date=today),
        encoding="utf-8",
    )
    print(f"Created {path}")


if __name__ == "__main__":
    main()
