# Window Playing · Vol. I

*Window shopping, but you get to play.*

[Play at Jolly Chubby Studio](https://jollychubbystudio.com/window-playing-vol-1/) · [櫥窗玩趣 · 第一集](https://jollychubbystudio.com/games/window-playing-vol-1/)

![Window Playing · Vol. I](art/960.webp)

Choose 繁 or EN to change the controls without interrupting a sequence.

[Download the standalone viewer](https://github.com/jaychtw/blender-sandbox-mechs/raw/refs/heads/main/index.html) and open the saved HTML in a recent browser with WebGL and gzip DecompressionStream support. It works offline. GitHub's file preview shows source.

Choose **A · Dougram**, **B · Terrapin** or **C · Nereid 03**. Drag to orbit and pinch or scroll to zoom. The camera follows movement. Front, Side and Rear change the camera position. Reset or Escape restores the starting position.

| Mode | Controls |
| --- | --- |
| Inspect | Original pose and camera controls |
| Actions | Pick a preset by name or number. Pause, replay, scrub the timeline or cycle through 1×, ½× and ¼×. |
| Free control | W/S to move forward and reverse, A/D to turn. Arrow keys and press-and-hold touch buttons also work. |

| Number | Dougram | Terrapin | Nereid 03 |
| --- | --- | --- | --- |
| 1 | Pulse shot with a fictional rifle prop | Patrol with a scanning pause | Hover |
| 2 | Run | March | Cruise |
| 3 | Dodge | Stumble and recover | Salvage pass |
| 4 | Jump | | |
| 5 | Jump and turn 180° | | |

The sequences are independent. The grid marks distance traveled. Switching modes or mechs resets the pose. Free control is a locomotion test on a flat surface.

## Nereid 03

![Nereid 03 in Cycles](studio/C-Nereid.jpg)

[Editable Blender scene](studio/C-Nereid.blend) · [Generator](studio/nereid.py)

This original submersible uses a buoyant hull, two shrouded impellers and paired claws. Choose **C** or open the page with `#C`. Salvage pass is a choreographed approach and grasp in open water. Free control moves horizontally at a fixed cruising depth with gentle heave. The browser uses simplified materials and runtime transforms. The Blender scene contains the static mesh, named collections, packed lettering, studio camera and lights.

To refresh model C after editing the scene, keep the moving collection names and corresponding pivots. From `studio` run the following with Blender 5.3 and Python 3.

```sh
blender -b C-Nereid.blend -P export.py
python3 embed.py
cd ..
node verify.cjs
```

The optional generator starts a fresh scene and replaces the blend in its working directory. It uses Arial Bold from macOS. To regenerate elsewhere, change the font path first. Opening the supplied scene does not require the generator.

## Implementation

The single HTML includes Three.js r128 under its embedded MIT license, the original compressed Blender mesh exports from Mech Studies and an editable final script. Search for “World-space bind coordinates” in the source for the rigid mesh groups. The triangle ranges are specific to these exports. Reordering the geometry requires remapping those ranges. Motion uses browser-side joint transforms and analytic leg IK. The Blender source files remain unmodified. Stumbling is choreographed. At extreme joint angles, rigid plates and linkage ends can overlap or separate.

Run `node verify.cjs` with Node 22+ from the repository root for a dependency-free motion check. It exercises the actual geometry, animations, mode changes and input handlers with a mock DOM and renderer. It does not test GPU rendering or physical touch input.

Dougram is a fan study based on supplied references to Fang of the Sun Dougram. Terrapin and Nereid 03 are original concepts. No affiliation with the original creators is implied.
