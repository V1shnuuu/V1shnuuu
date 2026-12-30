#!/bin/sh
# Compress the models that office.py exports (about 45 MB down to 2 MB). Needs Node.
set -e
cd "$(dirname "$0")/../docs"
npx --yes @gltf-transform/cli optimize office.glb office.glb --compress meshopt --flatten false --join false --instance false --palette false --simplify true --simplify-error 0.0003 --simplify-ratio 0
npx --yes @gltf-transform/cli optimize room.glb room.glb --compress meshopt --flatten false --join false --instance false --palette false --simplify false --prune-attributes false
