# evara-lessons-test

Basic trial of the Evara lessons inbox.

## How it works

1. Each engineer writes lessons only inside `lessons/<github-username>/`.
2. `scripts/new_lesson.py` creates a lesson file. It reads the username from `gh` (the signed-in GitHub account), not from Git settings.
3. The engineer opens a pull request.
4. The workflow `check-lessons` runs on every pull request. It uses **no secrets**. It checks:
   - the 5 lesson fields are filled in,
   - the `engineer` field matches the pull request author,
   - the file is inside the author's own folder,
   - no obvious client data (emails, phone numbers, amounts, file paths).
5. An admin reviews and merges.

## Lesson format

```markdown
---
engineer: <github-username>
department: bim
area: Revit
date: 2026-11-28
---

## Problem
## What failed
## What worked
## How it was checked
```

## Create a lesson

```
python scripts/new_lesson.py --department bim --area Revit --title "wall join error"
```
