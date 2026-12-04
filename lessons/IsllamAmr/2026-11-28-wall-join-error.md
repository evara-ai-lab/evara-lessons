---
engineer: IsllamAmr
department: bim
area: Revit
date: 2026-11-28
---

## Problem
Walls do not join at corners after linking a model.

## What failed
Using Join Geometry on each wall one by one.

## What worked
Allow Join on both wall ends, then re-run the pyRevit route.

## How it was checked
Checked in a 3D view on a test model with 40 corners.
