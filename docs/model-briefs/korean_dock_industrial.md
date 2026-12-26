# korean_dock_industrial (Industrial Dock) - agent brief

Updated 26 December 2026, first installation. Only the owner changes the decisions below.

## Current model (edit base = the game)

- `art/buildings/korean_dock_industrial/` (sha256 prefix):
  - `korean_dock_industrial.gr2` 4da02dc34c19
  - `korean_dock_industrial_damaged.gr2` 81a4da197ea2, `_damaged.hkt` 02152f8eb9c8
  - `korean_dock_industrial_con.gr2` 83d2ff140a20
- Triangles: 24,728 intact / 55,733 damaged (215 breaking bodies of the vanilla Japanese dock) / 15,425 construction.
- New houses (hall with three roofs, store, shelter, crane) on the platform of the Colonial Dock. The platform is not changed.
- Building site: made from this building alone. Platform, stone storey, walls and posts stand; every roof has its own fresh-timber
  frame under its own slope. The scaffold around it is the game's own dock scaffold, as on the Colonial Dock.
- After the fall the stone pier and the piles stay in the water.
- `gr2_lint` profiles `korean_dock_industrial` and `korean_dock_industrial_con`; frozen texture coordinates in `tools/gr2_lint/uv_contracts/korean_dock_industrial_r1.json` and `_con_r1.json`.
- Texture class small: one 2048 page of its own. It counts only after the owner confirmed it; the lint's `texture_budget` says so.

## How it shows in the game

- One unit, one file: `dock.xml` (this add-on). The Korean branch shows the Colonial model from the Discovery Age on and this one
  from the tech `industrialize` on. The switch is generated from `UPGRADES` in `tools/korean_visuals.py`.
- Each tier has its own building site (0, 33 and 66 % done), finished building and destruction. Foam ring, collapse smoke and the
  attack animation are the same as in the Colonial animation file.
- Bench: `zzTESTKoreanDockIndustrial` (22040), test wagon second row, button 12. It shows this version directly, in every age, and
  is placed at a shore like a dock.

## Attachments against the Colonial Dock (game axes, metres)

- Flag (`bone_flag_civ`): (1.95, 6.78, -2.40), Colonial (1.95, 6.78, -2.40). Garrison flag: (1.95, 4.87, -2.40), Colonial (1.95, 4.87, -2.40). Same mast.
- Hit point bar (`BONE_HITPOINTBAR`): from (-2.73, 6.92, -2.08) to (-2.73, 9.19, -2.08), raised with the roof.
- No ground decal, on purpose: the building stands in water. Selection plot 11 x 8, as on the Colonial Dock.

## Pages and intended shares

- `korean_shared_civic_industrial` (mata, 2048): shared with the other Industrial civic buildings.
- `korean_dock_matb` (matb, 2048): the platform page of the Colonial Dock. One page for both; a change shows on both Docks.
- `korean_castle_industrial_mata` / `_matb` (matc, matd): roof tiles, ridges and hips, the castle's own pages on purpose.
- `jade_guardians_r43` (mate): the roof beasts. `korean_shared_props_r6` (matf): crane, goods, lanterns.
- `korean_shared_matc_r65` (matg): fresh timber and posts. `matz`: the vanilla break page, damaged only.

## Owner decisions

- 26 December 2026: this design goes into the game before the Korean branch is merged.
- 26 December 2026: one 2048 page plus the platform page shared with the Colonial Dock.
- 26 December 2026: every age version is a pair, the real building that evolves and its own test bench (`AGENTS.md` rule 7).

## Frozen

- The look of the finished building. Obstruction as on the Colonial Dock (4 x 3 radius).

## Open

- First game test: destruction, foam and smoke, construction with the game's scaffold, the flag, placement at a shore, the look in the game's water.
- The owner's confirmation of the texture class.
