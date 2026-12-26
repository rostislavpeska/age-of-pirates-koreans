# korean_stable_industrial (Industrial Stable) - agent brief

Updated 26 December 2026, first installation. Only the owner changes the decisions below.

## Current model (edit base = the game)

- `art/buildings/korean_stable_industrial/` (sha256 prefix):
  - `korean_stable_industrial.gr2` 7e5b1f492b5c
  - `korean_stable_industrial_damaged.gr2` de78db8993f3, `_damaged.hkt` 6c88c680cff6
  - `korean_stable_industrial_con.gr2` 4bfa51bc9f8a
- Triangles: 10,800 intact / 28,075 damaged (112 breaking bodies of the vanilla Asian stable) / 8,725 construction.
- Building site: made from this building alone, no timber from the Colonial site. Each of the three roofs (lower, upper, stall wing)
  has its own fresh-timber frame under its own slope. Kept: stone feet, walls, posts, stall partitions and rails, yard wall. Left
  out: tiles, windows, doors, ornament, hay, goods, tying rail and flag pole. The two-way shape check passes.
- `gr2_lint` profiles `korean_stable_industrial` and `korean_stable_industrial_con`; frozen texture coordinates in `tools/gr2_lint/uv_contracts/korean_stable_industrial_r1.json` and `_con_r1.json`.
- Texture class small: one 2048 page of its own. It counts only after the owner confirmed it; the lint's `texture_budget` says so.

## How it shows in the game

- One unit, one file: `stable.xml` (this add-on). The Korean branch shows the Colonial model from the tech `colonialize` on and this one
  from `industrialize` on; before that the vanilla Asian stable. The switch is generated from `UPGRADES` in `tools/korean_visuals.py`.
- Each tier has its own building site (0, 33 and 66 % done), finished building and destruction. The stable does not shoot.
- Bench: `zzTESTKoreanStableIndustrial` (22038), test wagon second row, button 10. It shows this version directly, in every age.

## Attachments against the Colonial stable (game axes, metres)

- Two horses (`bone_horse1`, `bone_horse2`): same two animations, same places as in the finished Colonial stable, inside the stall
  wing. Finished and breaking model use one place; the Colonial breaking model has them 0.58 m aside.
- Hit point bar: unchanged.
- Flag (`bone_flag_civ`): the Colonial height, moved from (-2.23, 5.87, 4.08) to (-3.20, 5.87, 5.00). The pole stands free in the
  corner of the yard and ends at 7.08 like the Colonial one; there it went through the wing roof.

## Pages and intended shares

- `korean_shared_civic_industrial` (mata, 2048): shared with the Industrial Consulate, Market and Barracks.
- `korean_castle_industrial_mata` / `_matb` (matc, matd): roof tiles, ridges and hips, the castle's own pages on purpose.
- `jade_guardians_r43` (mate): the roof beasts. `korean_shared_props_r6` (matf): jars, mangers, hay, trough.
- `korean_shared_matc_r65` (matg): construction timber and inner walls only. `matz`: the vanilla break page, damaged only.

## Owner decisions

- 26 December 2026: the look is approved; the building goes into the game.
- 26 December 2026: the ground decal is the floor of the yard; no second floor in the model.
- 26 December 2026: every age version is a pair, the real building that evolves and its own test bench (`AGENTS.md` rule 7).

## Frozen

- The look of the finished building. Goods stand on the ground (height 0.00), not on a paving.
- Ground decal of the Colonial Stable, 10 x 13.5 m, same size and turn; obstruction as on the Colonial Stable.

## Known false positives

- `handedness` reads 0.559 intact (usual limit 0.6). The profile sets `min_fraction` 0.55 with the reason: walls, timber and windows
  reuse the same strip mirrored. A model that is mirrored as a whole would read 0.441.
- Collision pairing: the median distance is 0.0211 m, the same as in the untouched vanilla stable; the usual limit is 0.02.

## Open

- First game test: destruction, construction, the horses in the stalls, the flag, placement near other buildings, the yard on grass,
  snow and sand.
- The owner's confirmation of the texture class.
