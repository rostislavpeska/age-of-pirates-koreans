# korean_monastery_industrial (Industrial Monastery) - agent brief

Updated 26 December 2026, first installation. Only the owner changes the decisions below.

## Current model (edit base = the game)

- `art/buildings/korean_monastery_industrial/` (sha256 prefix):
  - `korean_monastery_industrial.gr2` 2bd7c11e9494
  - `korean_monastery_industrial_damaged.gr2` 1b55b7b2b90a, `_damaged.hkt` 3a5eb91085de
  - `korean_monastery_industrial_con.gr2` 7a3be22265f6
- Triangles: 18,392 intact / 33,513 damaged (111 breaking bodies of the vanilla Japanese monastery) / 9,454 construction.
- Building site: made from this building alone, no timber from the Colonial site. Terrace, stairs and stone storey stand from the
  start; every storey stands on the one below and every roof has its own fresh-timber frame under its own slope. Left out: tiles,
  windows, doors, ornament, railings, bell, lanterns and goods.
- `gr2_lint` profiles `korean_monastery_industrial` and `korean_monastery_industrial_con`; frozen texture coordinates in `tools/gr2_lint/uv_contracts/korean_monastery_industrial_r1.json` and `_con_r1.json`.
- Texture class small: one 2048 page of its own. It counts only after the owner confirmed it; the lint's `texture_budget` says so.

## How it shows in the game

- One unit, one file: `monastery.xml` (this add-on). The Korean branch shows the Colonial model from the Discovery Age on and this one
  from the tech `industrialize` on. The switch is generated from `UPGRADES` in `tools/korean_visuals.py`.
- Each tier has its own building site (0, 33 and 66 % done), finished building and destruction. The attack animations are the same
  as in the Colonial animation file.
- Bench: `zzTESTKoreanMonasteryIndustrial` (22039), test wagon second row, button 11. It shows this version directly, in every age.

## Attachments against the Colonial monastery (game axes, metres)

- Flag (`bone_flag_civ`): from (0.00, 11.63, 0.00) to (1.15, 15.95, -1.20). The mast stands on the top roof, ends at 17.27 and keeps
  its Colonial length above the roof.
- Hit point bar (`BONE_HITPOINTBAR`): from (1.20, 11.66, 0.04) to (2.35, 15.98, -1.16); same place beside the flag as before.
- Ground decal: the one of the Colonial monastery, 10 x 10 m instead of 8 x 8 in every state, so that everything on the ground stands on its paint.

## Pages and intended shares

- `korean_shared_civic_industrial` (mata, 2048): shared with the Industrial Consulate, Market, Barracks and Stable.
- `korean_castle_industrial_mata` / `_matb` (matc, matd): roof tiles, ridges and hips, the castle's own pages on purpose.
- `jade_guardians_r43` (mate): the roof beasts. `korean_shared_props_r6` (matf): bell, lanterns and goods.
- `korean_shared_matc_r65` (matg): construction timber only. `matz`: the vanilla break page, damaged only.

## Owner decisions

- 26 December 2026: the building goes into the game.
- 26 December 2026: the ground decal is the floor of a plot; no second floor in the model.
- 26 December 2026: every age version is a pair, the real building that evolves and its own test bench (`AGENTS.md` rule 7).

## Frozen

- The look of the finished building. Obstruction as on the Colonial Monastery (4 x 4 radius).

## Open

- First game test: destruction, construction, the flag, placement near other buildings, the larger decal on grass, snow and sand.
- The owner's confirmation of the texture class.
