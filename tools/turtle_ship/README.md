# zpKoreanTurtleShip: how the ship was built (2026-12-24)

Built first in an unpushed Age of Pirates branch (`feat/turtle-ironclad`); the owner placed it here: "the ship doesn't belong to
Age of Pirates directly but to the companion Korean mod". This folder is now its only source.

Owner: "use the blendif Opus variant", wood "more promounced", "play a bit with ambient occlussion",
"basically Ironclad clone with ironclad like skeleton with bone muzzles on cannons".

Source: `model-55f2.glb` of the turtle-ship remake (blendify-2, branch `handover/turtle-ship-remake-score-page`, issue 3256).
Vanilla inputs (extract with bartool, never committed here): `Art/units/naval/ironclad/*`, `Data/protoy.xml`.

Run from the Age of Pirates checkout next to this one (it owns the GR2 and DDT writers), with a work folder `S` that holds
`van/iron`, `tex`, `out`, `dds` and a copy of these scripts:
`ao_bake.py` (Cycles AO) -> `wood.py` (wood, AO, relief) -> textures with `scripts/havok/ddt_dxt1.py`
(green channel of the normal maps flipped: the game reads DirectX normals) -> `build.py S` (intact, damaged, idle, walk)
-> `verify.py S` -> `update.py S` (from this repo; art only; records: `records.py`) -> `dump.py` + `gshot.py` (render of the installed files).

Set `TURTLE_SOURCE` to the folder with `model-55f2.glb`. This is a record, not a general tool.
The owner tested the first version in the game on 2026-12-24 ("Looks really nice!"). Pages `matA` and `matB` are 2048.

## Second pass (owner, 2026-12-24)

Asked: player colour on green parts, almond hull, taller and thinner masts with the garrison flag on the small and the civ flag
on the big one, worn corners, armour paint, sails closer to the Fuchuan, real gilding, thicker oars with bigger holes.

`shape.py` writes `tex/v2.glb` from the source (width x w(z) for hull, roof, cannons, oars; masts; flag points; oar shaft x1.9 and
blade x1.3; ports x1.35; clips, rest pose and bind matrices follow; `chk.py` checks them) -> `ao_bake.py tex/v2.glb` -> `wood.py`
-> `finish.py` (sails, gold, wear, iron, Details map) -> `scene.py` (inspection .blend) -> `build.py` and `verify.py` with
`TURTLE_GLB=tex/v2.glb` -> DDTs one at a time (each needs about 0.4 GB; seven at once ran out of memory) -> `update.py S`.
Texture scripts run without `TURTLE_GLB`: the page layout comes from the source model. Run them from the work folder.
Player colour: `Details.R` on page B only, in `matb` and the debris material `matz`, checked with `aoe3de-player-colour`.
The sails are painted by code after looking at the vanilla Fuchuan; no vanilla pixels are in them. Second pass not yet game-observed.

## Third pass (owner, 2026-12-24): sails, size

- Closing: "look at Fuchuan animation, it doesn't fold the pieces, it simply shrinks ... the bars stay consistent and move, the cloth
  scales", "on the bottom of the mast as it was". Bars slide down at full size, cloth to 25% height (`FURL`, `LOW` in `shape.py`).
  Each cloth panel has one bone with a pure vertical scale and its mesh on a `_cloth` child bone. Folding panels were rejected.
- Turn: front 8, rear 12 degrees (`SAILYAW`), port end towards the bow. 28 degrees was "too much". The turn is in the mesh, not in a bone.
- "7% smaller": `KS=.93` in `build.py`, about the waterline.
- Names: 16 random Korean ship names (`SHIP_NAMES` in `records.py`), shown as every vanilla warship shows its own.
- Replaces the Monitor (owner: "same class civ specific replacement rather than additional ship"): same Dock buttons, Monitor and
  its upgrades off for Koreans (`DOCKS` in `records.py`). Home city cards untouched, owner refactors them later.
- The owner approved it in Blender (`turtle-ship-v4.blend`) before the install. Not yet seen in the game.

## Records, portrait and icon (owner, 2026-12-24)

"same abilities and similar stats as monitor rather than ironclad (slightly weaker but +1 build limit) and buildable from Age 3 but
the long range ability unlocks in Age 4"; "two level - one Industrial age - making the Turtle ship equal to Monitor ... and one
imperial miroring the imperial monitor". `records.py` writes the unit, tactics, ability, upgrades, Dock buttons and strings from the
vanilla Monitor and can run again. It replaces the first Ironclad values. AoP maps that forbid warships forbid this ship too.
Portrait and icon: AoP skill `icon-forge`, "Ship portraits" (record: `tools/provenance/portraits_2026-12-24/`).

## Sail bars like the mast (owner, 2026-12-25)

"edit the texture only and re export texture into game without exporting the whole model". The bar strip on page A (x 1036, y 238,
995 x 54) was a third lighter than the mast. Its colour is multiplied by .74 .76 .78 (median of the mast) and patched into the
installed `matA_BaseColor.ddt` with AoP `ddt_patch.py`, only the blocks of that strip. No model was exported. `finish.py` does not
hold this step: after a new run of it, patch again. Not yet seen in the game.
