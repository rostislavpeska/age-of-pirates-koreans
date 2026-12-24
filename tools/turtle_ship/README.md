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

## Records, portrait and icon (owner, 2026-12-24)

"same abilities and similar stats as monitor rather than ironclad (slightly weaker but +1 build limit) and buildable from Age 3 but
the long range ability unlocks in Age 4"; "two level - one Industrial age - making the Turtle ship equal to Monitor ... and one
imperial miroring the imperial monitor". `records.py` writes the unit, tactics, ability, upgrades, Dock buttons and strings from the
vanilla Monitor and can run again. It replaces the first Ironclad values. AoP maps that forbid warships forbid this ship too.
Portrait and icon: AoP skill `icon-forge`, "Ship portraits" (record: `tools/provenance/portraits_2026-12-24/`).
