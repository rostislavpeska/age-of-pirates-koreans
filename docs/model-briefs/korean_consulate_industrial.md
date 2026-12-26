# korean_consulate_industrial (Industrial Consulate) - agent brief

Updated 26 December 2026, first installation. Only the owner changes the decisions below.

## Current model (edit base = the game)

- `art/buildings/korean_consulate_industrial/` (sha256 prefix):
  - `korean_consulate_industrial.gr2` 21c6e28de30c
  - `korean_consulate_industrial_damaged.gr2` f4d725caa054, `_damaged.hkt` 4c527764824b
  - `korean_consulate_industrial_con.gr2` ba143dcd9963
- Triangles: 23,688 intact / 42,746 damaged (99 breaking bodies of the vanilla consulate) / 11,803 construction.
- Building site: made from this building alone, no timber from the Colonial site. Every roof (lower, upper and gate roof) has its own
  fresh-timber frame under its own slope, with rafters, corner rafters, eaves beams and its ridge beam. Kept:
  walls, posts and floors of both storeys, the upper storey's sill and the gate. Left out: tiles, windows, doors, ornament, props and flags.
  A two-way shape check passes: timber lies within 0.35 m under every roof and nothing stands outside the finished outline.
- Walls and frame of the site have an inner side 8 mm behind the outer one. Materials there are single-sided, so without
  roof and windows a wall without an inner side is a hole.
- `gr2_lint` profiles `korean_consulate_industrial` and `korean_consulate_industrial_con`; frozen texture coordinates in `tools/gr2_lint/uv_contracts/korean_consulate_industrial_r1.json` and `_con_r1.json`.
- Texture class small: one 2048 page. The owner accepted this limit (`owner_authorization.json`, `owner-industrial-civic-limits-2026-12-26`) and the model keeps it (one 2048 page of its own). The lint's `texture_budget` still fails: it reads the class and the building's name from the answer itself, and the answer names neither.

## How it shows in the game

- One unit, one file: `consulate.xml` (hosted by Age of Pirates; refresh with `python tools/korean_visuals.py --write-aop`). The Korean branch shows the Colonial model from the first age and this one
  from the tech `industrialize` on. The switch is generated from `UPGRADES` in `tools/korean_visuals.py`.
- Each tier has its own building site (0, 33 and 66 % done), finished building and destruction.
- Bench: `zzTESTKoreanConsulateIndustrial` (22035), test wagon second row, button 7. It shows this version directly, in every age.

## Pages and intended shares

- `korean_shared_civic_industrial` (mata, 2048): the one new page, shared with the Industrial Market.
- `korean_castle_industrial_mata` / `_matb` (matc, matd): roof tiles, ridges and hips, the castle's own pages on purpose.
- `jade_guardians_r43` (mate): the roof beasts. `korean_shared_props_r6` (matf): yard goods.
- `korean_shared_matc_r65` (matg): construction timber only. `matz`: the vanilla break page, damaged only.

## Owner decisions

- 26 December 2026: the look is approved; both Industrial buildings go into the game.
- 26 December 2026: every age version is a pair, the real building that evolves and its own test bench (`AGENTS.md` rule 7).

## Frozen

- The look of the finished building, with the player-colour strip on the yard wall.
- Attachment points copied from the Colonial Consulate; only the flag and the hit-point bar moved with the higher roof.
- Ground decal 10 x 10 m and obstruction 4 x 4: as on the Colonial Consulate.

## Known false positives

- `check_hkt` with the castle's limits reads scale 1.0186 and median pivot error 0.023 m: the vanilla Japanese consulate and the
  Colonial Consulate read the same. All 146 bodies pair and the farthest vertex lies 0.021 m outside its hull (limit 0.1).
- A contact check with 2 cm tolerance lists one yard-wall tile end near the gate: it lies against its neighbour.

## Open

- First game test: destruction, construction, placement near other buildings. The eaves reach further out than on the Colonial one.
