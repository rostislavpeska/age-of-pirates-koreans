# korean_market_industrial (Industrial Market) - agent brief

Updated 26 December 2026, first installation. Only the owner changes the decisions below.

## Current model (edit base = the game)

- `art/buildings/korean_market_industrial/` (sha256 prefix):
  - `korean_market_industrial.gr2` 560bafa82fe1
  - `korean_market_industrial_damaged.gr2` 71659daf2109, `_damaged.hkt` cf0e69736f47
  - `korean_market_industrial_con.gr2` d3831311836b
- Triangles: 25,782 intact / 57,283 damaged (163 breaking bodies of the vanilla market) / 13,396 construction.
- Building site: made from this building alone, no timber from the Colonial site. Every roof (main, skirt, porch and pavilion roof and the three tower roofs) has its own
  fresh-timber frame under its own slope, with rafters, corner rafters, eaves beams and its ridge beam. Kept:
  walls and posts at full height, the gallery floor and the tower. Left out: tiles, windows, doors, ornament, props and flags.
  A two-way shape check passes: timber lies within 0.35 m under every roof and nothing stands outside the finished outline.
- Walls and frame of the site have an inner side 8 mm behind the outer one. Materials there are single-sided, so without
  roof and windows a wall without an inner side is a hole.
- Roof layers: tiles and underside lie 4 mm apart. Two four-sided panels of the underside were split along the other
  diagonal and cut through the tiles (one black tile on the main roof, one dark spot at the porch corner). They now
  follow the tiles' diagonal; no point, normal or texture coordinate moved.
- `gr2_lint` profiles `korean_market_industrial` and `korean_market_industrial_con`; frozen texture coordinates in `tools/gr2_lint/uv_contracts/korean_market_industrial_r1.json` and `_con_r1.json`.
- Texture class medium: 2048 + 1024. The owner accepted this limit (`owner_authorization.json`, `owner-industrial-civic-limits-2026-12-26`) and the model keeps it (2048 + 1024 of its own). The lint's `texture_budget` still fails: it reads the class and the building's name from the answer itself, and the answer names neither.

## How it shows in the game

- One unit, one file: `trade_market.xml` (this add-on). The Korean branch shows the Colonial model from the first age and this one
  from the tech `industrialize` on. The switch is generated from `UPGRADES` in `tools/korean_visuals.py`.
- Each tier has its own building site (0, 33 and 66 % done), finished building and destruction.
- Bench: `zzTESTKoreanMarketIndustrial` (22036), test wagon second row, button 8. It shows this version directly, in every age.

## Pages and intended shares

- `korean_shared_civic_industrial` (mata, 2048): shared with the Industrial Consulate.
- `korean_market_industrial_matb` (matb, 1024, cut-out): own page for stall goods, awning and lantern lines.
- `korean_castle_industrial_mata` / `_matb` (matc, matd): roof tiles, ridges and hips, the castle's own pages on purpose.
- `jade_guardians_r43` (mate): the roof beasts. `korean_shared_props_r6_2` (matf): goods.
- `korean_shared_matc_r65` (matg): construction timber only. `matz`: the vanilla break page, damaged only.

## Owner decisions

- 26 December 2026: the look is approved; both Industrial buildings go into the game.
- 26 December 2026: every age version is a pair, the real building that evolves and its own test bench (`AGENTS.md` rule 7).

## Frozen

- The look of the finished building. The two floors that nobody sees were split into 2 x 2 mirrored cells for texture sharpness.
- Attachment points copied from the Colonial Market; only the flag and the hit-point bar moved with the higher roof.
- Ground decal 12 x 12 m and obstruction: as on the Colonial Market.

## Known false positives

- `handedness` reads 0.590 intact (usual limit 0.6). The profile sets `min_fraction` 0.55 with the reason: many walls reuse the
  same strip mirrored. A model that is mirrored as a whole would read 0.41.
- A contact check with 2 cm tolerance lists the corner tower and the stair treads: thin joints without hidden faces.

## Open

- First game test: destruction, construction, placement near other buildings.
- The damaged model has 57,267 triangles, the Industrial castle 46,974: watch the frame rate with many markets breaking.
- The hit-point bar sits about 7 cm below the ridge top next to it.
