# Art pipeline

Python 3.13 with `pip install bpy pillow numpy`, about 1 GB. Work folder outside the repository, here `$W`.

```
cd art
python render_items.py $W/items 256 64 [id …]
python chars.py $W/chars 1024 64 [id …]        # id-r = stands right, looks left
python build_scenes.py low $W/scenes [area]     # previews, find changed regions
python build_scenes.py high $W/scenes [area]    # final, skips existing files
python pack.py $W/items $W/chars $W/scenes      # takes over only what was rendered
cd .. && npm run build
```

| File | Content |
|---|---|
| `lib.py` | modelling, materials, light, camera |
| `items.py` | one function per item, `ITEMS` maps sprite id to function |
| `chars.py` | portraits |
| `scenes.py` | areas: `areaN(done)` builds the state after the finished tasks and returns the pin points |

- Scene state n contains tasks 1 to n. The game stacks patch n on n−1, so the order of tasks in an area is fixed.
- `pack.py` handles single sprites and single areas (an area only complete) and rewrites only files whose content changed. Start with an empty `$W`: old renders in it would overwrite newer pictures.
- Scenes are 3:4 (0022). Phones show a part of the width and slide to the current pin.
- `render_items.py` frames each model automatically.
