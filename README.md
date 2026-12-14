# Blender Sandbox · Mechs

[Download the standalone viewer](https://github.com/jaychtw/blender-sandbox-mechs/raw/refs/heads/main/index.html) and open the saved HTML in a recent browser with WebGL and gzip DecompressionStream support. It works offline. GitHub's file preview shows source.

Choose **A · Dougram** or **B · Terrapin**. Drag to orbit and pinch or scroll to zoom. The camera follows movement. Front, Side and Rear change the camera position. Reset or Escape restores the starting position.

| Mode | Controls |
| --- | --- |
| Inspect | Original pose and camera controls |
| Actions | Pick a preset by name or number. Pause, replay, scrub the timeline or cycle through 1×, ½× and ¼×. |
| Free control | W/S to move forward and reverse, A/D to turn. Arrow keys and press-and-hold touch buttons also work. |

| Number | Dougram | Terrapin |
| --- | --- | --- |
| 1 | Pulse shot with a fictional rifle prop | Patrol with a scanning pause |
| 2 | Run | March |
| 3 | Dodge | Stumble and recover |
| 4 | Jump | |
| 5 | Jump and turn 180° | |

The sequences are independent. The grid marks distance traveled. Switching modes or mechs resets the pose. Free control is a locomotion test on a flat surface.

## Implementation

The single HTML includes Three.js r128 under its embedded MIT license, the original compressed Blender mesh exports from Mech Studies and an editable final script. Search for “World-space bind coordinates” in the source for the rigid mesh groups. The triangle ranges are specific to these exports. Reordering the geometry requires remapping those ranges. Motion uses browser-side joint transforms and analytic leg IK. The Blender source files remain unmodified. Stumbling is choreographed. At extreme joint angles, rigid plates and linkage ends can overlap or separate.

Run `node verify.cjs` with Node 22+ from the repository root for a dependency-free motion check. It exercises the actual geometry, animations, mode changes and input handlers with a mock DOM and renderer. It does not test GPU rendering or physical touch input.

Dougram is a fan study based on supplied references to Fang of the Sun Dougram. Terrapin is an original concept. No affiliation with the original creators is implied.
