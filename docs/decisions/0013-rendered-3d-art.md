# 0013 – Art is rendered from 3D models written in Python

- **Status:** accepted
- **Date:** 2026-12-26

## Context
The owner asked for really good graphics. Copying or tracing other games is out.

## Decision
All pictures are modelled in code (`art/`) and rendered with Blender (`bpy`, Cycles). The game ships only webp files.

## Rationale
Consistent light and style for all items; new items cost a few lines; origin of every picture is provable.

## Alternatives
- Hand-written SVG: flatter look. The owner compared items, scenes and all portraits side by side and kept Blender (2026-12-26).
- Live 3D with Three.js: close in look, but about 0.5 MB per portrait plus the library, and the first dependency (0012).
- Asset packs: licence questions, mixed styles.
