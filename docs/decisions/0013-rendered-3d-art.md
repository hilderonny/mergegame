# 0013 – Art is rendered from 3D models written in Python

- **Status:** assumption
- **Date:** 2026-12-26

## Context
The owner asked for really good graphics. Copying or tracing other games is out.

## Decision
All pictures are modelled in code (`art/`) and rendered with Blender (`bpy`, Cycles). The game ships only webp files.

## Rationale
Consistent light and style for all items; new items cost a few lines; origin of every picture is provable.

## Alternatives
- Hand-written SVG: flatter look.
- Asset packs: licence questions, mixed styles.
