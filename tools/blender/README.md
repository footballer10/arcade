# Blender models

Models are built by Python scripts run with Blender as a Python module (no Blender app needed), then compressed.
One script per set: `avatar.py` (character, hair, hats → `core/models/avatar.glb`), `coingrab.py` (→ `games/_template/models.glb`).
A game's own props: `tools/blender/<id>.py` → `games/<id>/models.glb`.

## Setup (once per session, ~1 min)
```bash
python3 -m venv /tmp/bl && /tmp/bl/bin/pip install -q bpy==5.2.5          # Blender 5.2 as a Python module
mkdir -p /tmp/gt && (cd /tmp/gt && npm init -y >/dev/null && npm i -q @gltf-transform/cli@4)
```
## Build
```bash
/tmp/bl/bin/python tools/blender/<name>.py                                   # writes tools/blender/out/<name>.glb
/tmp/gt/node_modules/.bin/gltf-transform meshopt tools/blender/out/<name>.glb games/<id>/models.glb   # ~3x smaller
```
## Rules
- Write coordinates in three.js terms with the helpers in `common.py` (`V`, `sphere`, `box`, `tube`, `star`, …): y up, front = +z.
- Each top-level object is one model (`lib.get('name')`); children named `j_…` stay separate joints you can move/rotate.
- Material **names** pick the look in the game (see `core/models.js`): any name = toon color; `gold…` = warm glow;
  `…Glow` = unlit; `…Flat` = faceted; `…NoInk` = no outline. Name a part `tint` / `shirt` / … and pass a color to recolor it.
- Keep it light: a prop ≲ 3k triangles, use `sub=1` subdivision at most; check size after compressing.
- In the game: `const lib = await ctx.models(new URL('./models.glb', import.meta.url).href).catch(() => null)`, then
  `lib.get('coin')` per object (copies share geometry; freed automatically when the game stops). Keep a simple
  code-drawn fallback for when `lib` is null.
