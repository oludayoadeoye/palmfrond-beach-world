# Palmfrond Cove

A small, interactive tropical beach world built with Blender, the Rust Blender MCP bridge, and Three.js. The scene features a palm-thatch coconut kiosk, coconut display, three palm trees, a boardwalk, loungers, an umbrella, a turquoise lagoon, and warm golden-hour lighting.

## Run locally

From this directory:

```bash
python3 -m http.server 4173
```

Open <http://localhost:4173>.

The 3D model is loaded from `assets/palmfrond-beach.glb`. Three.js and its addons are loaded from jsDelivr, so an internet connection is required when running the page.

## Controls

- Drag to orbit around the beach.
- Scroll to zoom.
- Select Beach, Store, or Shoreline to move the camera.
- Click scene objects for contextual details.
- Toggle Breeze to animate the palm canopy, and Sunset/Moonlight to change the lighting.

## Blender source

- `blender/palmfrond-beach.blend` — editable scene used for the web export.
- `blender/palmfrond-beach-source.blend` — pre-export editable checkpoint.
- `blender/*.py` — procedural scene construction and refinement scripts.
- `screenshots/beach-hero.png` — rendered Blender preview.

The GLB was exported with the Rust Blender MCP Web preset and re-import verified: 269 mesh objects, 80,112 triangles, and 17 materials. The game-profile scene audit reported zero errors; remaining warnings are mostly intentional open foliage/curve surfaces and a few text/roof surfaces.
