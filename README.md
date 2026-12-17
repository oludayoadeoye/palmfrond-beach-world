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

## Water rendering

The lagoon uses a custom GPU Gerstner-wave shader in Three.js. Four overlapping wave components displace the water surface on the GPU; the fragment shader adds Fresnel colour, sun glints, crest shimmer, and animated shoreline foam. Wave time is driven by the render loop, with no CPU-side vertex rewrite each frame.

## Blender source

- `blender/palmfrond-beach.blend` — editable scene used for the web export.
- `blender/palmfrond-beach-source.blend` — pre-export editable checkpoint.
- `blender/*.py` — procedural scene construction and refinement scripts.
- `screenshots/beach-hero.png` — rendered Blender preview.
- `screenshots/beach-gerstner-preview.png` — browser preview of the animated water implementation.

The GLB was exported with the Rust Blender MCP Web preset and re-import verified: 269 mesh objects, 80,112 triangles, and 17 materials. The game-profile scene audit reported zero errors; remaining warnings are mostly intentional open foliage/curve surfaces and a few text/roof surfaces.
