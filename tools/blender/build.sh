#!/bin/sh
# tools/blender/build.sh <id>  → runs <id>.py and compresses out/<id>.glb into games/<id>/models.glb (see README)
set -e; cd "$(dirname "$0")"
/tmp/bl/bin/python "$1.py" | grep -E "exported|Error|error" || true
/tmp/gt/node_modules/.bin/gltf-transform meshopt "out/$1.glb" "../../games/$1/models.glb" >/dev/null
ls -l "../../games/$1/models.glb" | awk '{print int($5/1024) " KB"}'
