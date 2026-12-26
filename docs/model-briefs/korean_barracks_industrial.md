# korean_barracks_industrial (Industrial Barracks) - agent brief

Updated 26 December 2026, first installation. Only the owner changes the decisions below.

## Current model (edit base = the game)

- `art/buildings/korean_barracks_industrial/` (sha256 prefix):
  - `korean_barracks_industrial.gr2` e485159335a5
  - `korean_barracks_industrial_damaged.gr2` aad98775ad72, `_damaged.hkt` e46dc2da77dd
  - `korean_barracks_industrial_con.gr2` edbe9c7bcf46
- Triangles: 16,186 intact / 35,023 damaged (144 breaking bodies of the vanilla Asian barracks) / 7,877 construction.
- Building site: made from this building alone, no timber from the Colonial site. Each of the four roofs (hall, upper storey, wing,
  pavilion) has its own fresh-timber frame under its own slope. Kept: foundation, walls, posts, yard walls and gate posts. Left out:
  tiles, windows, doors, ornament, goods and flags. The two-way shape check passes.
- `gr2_lint` profiles `korean_barracks_industrial` and `korean_barracks_industrial_con`; frozen texture coordinates in `tools/gr2_lint/uv_contracts/korean_barracks_industrial_r1.json` and `_con_r1.json`.
- Texture class small: one 2048 page of its own. It counts only after the owner confirmed it; the lint's `texture_budget` says so.

## How it shows in the game

- One unit, one file: `bansho.xml` (this add-on). The Korean branch shows the Colonial model from the tech `colonialize` on and this one
  from `industrialize` on; before that the vanilla Asian barracks. The switch is generated from `UPGRADES` in `tools/korean_visuals.py`.
- Each tier has its own building site (0, 33 and 66 % done), finished building and destruction, and the vanilla attack animations.
- Bench: `zzTESTKoreanBarracksIndustrial` (22037), test wagon second row, button 9. It shows this version directly, in every age.

## Pages and intended shares

- `korean_shared_civic_industrial` (mata, 2048): shared with the Industrial Consulate and Market.
- `korean_castle_industrial_mata` / `_matb` (matc, matd): roof tiles, ridges and hips, the castle's own pages on purpose.
- `jade_guardians_r43` (mate): the roof beasts. `korean_shared_props_r6` (matf): yard goods.
- `korean_shared_matc_r65` (matg): construction timber only. `matz`: the vanilla break page, damaged only.

## Owner decisions

- 26 December 2026: the look is approved, with a yard without paving; the building goes into the game.
- 26 December 2026: the ground decal is the floor of the yard; no second floor in the model.
- 26 December 2026: every age version is a pair, the real building that evolves and its own test bench (`AGENTS.md` rule 7).

## Frozen

- The look of the finished building. Goods and training gear stand on the ground (height 0.00), not on a paving.
- Ground decal of the Colonial Barracks, 10 x 10 m, same size and turn in every stage; obstruction as on the Colonial Barracks.

## Known false positives

- `handedness` reads 0.585 intact (usual limit 0.6). The profile sets `min_fraction` 0.55 with the reason: walls, timber and windows
  reuse the same strip mirrored. A model that is mirrored as a whole would read 0.415.

## Open

- First game test: destruction, construction, placement near other buildings, the yard on grass, snow and sand.
- The owner's confirmation of the texture class.
