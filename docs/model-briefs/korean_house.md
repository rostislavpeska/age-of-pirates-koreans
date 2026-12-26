# korean_house (Hanok A, B and C in three ages) - agent brief

Updated 26 December 2026: the bigger Hanok replaces the first one. Only the owner changes the decisions below.

## Current models (edit base = the game)

`art/buildings/korean_house/` holds Discovery and Colonial, `art/buildings/korean_house_industrial/` holds Industrial. sha256 prefixes; triangles are finished / breaking / building site.

| House | Name | `.gr2` | `_damaged.gr2` | `_damaged.hkt` | `_con.gr2` | Triangles |
|---|---|---|---|---|---|---|
| A Discovery | `korean_house_a_age0` | 7421b65ec237 | 9159021928eb | db02f96f1a00 | 09e51cb57974 | 3,920 / 16,904 / 3,662 |
| A Colonial | `korean_house_a` | 963a52887896 | ff7a6815b688 | 3f749070a0a0 | 09f8281d6f0c | 5,120 / 17,473 / 4,151 |
| A Industrial | `korean_house_industrial_a` | ea6ea680ce51 | 0423bad6c3f6 | cabb81813f1e | ee2f946c56a0 | 7,176 / 21,656 / 4,713 |
| B Discovery | `korean_house_b_age0` | a6755ab2c689 | 9f80dd8f55b2 | e9890633c8c2 | be8cdeb91e42 | 3,912 / 14,221 / 3,408 |
| B Colonial | `korean_house_b` | 24d86b0f6965 | 419bcc060710 | 7de7b0a24070 | 883fcb30b83a | 5,996 / 16,020 / 4,306 |
| B Industrial | `korean_house_industrial_b` | f0fbf7a17a5c | eeb3a51d10a9 | 61be13250135 | 99c859d48888 | 8,016 / 18,182 / 5,564 |
| C Discovery | `korean_house_c_age0` | 42a51b257370 | 6677f2e56b3a | b517bba42ce1 | 4a3d02a56abd | 4,066 / 14,120 / 3,360 |
| C Colonial | `korean_house_c` | 911f920fa28c | 67a76b2e2e74 | d0debdbc8471 | c24a729ba224 | 6,068 / 16,132 / 4,508 |
| C Industrial | `korean_house_industrial_c` | 29091223294e | bd527c6e5f0c | a1413556e719 | 67a82aa12e5e | 6,808 / 19,003 / 5,141 |

- Breaking models: Havok bodies of the vanilla `japan_shrine_age2_01` (A), `_02` (B) and `_03` (C), refitted to these pieces. After the fall the stone or wood foot stays.
- Building sites: made from each house alone, with its own fresh-timber roof frame under its own slope.
- `gr2_lint`: 18 profiles (each name and `<name>_con`), all without FAIL or SKIP. Frozen texture coordinates in `tools/gr2_lint/uv_contracts/<name>_bigger_r1.json`.

## How it shows in the game

- One unit `zpHouseKorean`, one file `korean_house.xml`: House A, B or C by variation, straw first, grey tiles from the tech `colonialize`, jade tiles from `industrialize`.
  Nothing is upgraded by hand.
- Benches, one per house and age, on the test wagon: `zzTESTKoreanHouseAge0A/B/C`, `zzTESTKoreanHouseA/B/C`, `zzTESTKoreanHouseIndustrialA/B/C` (22041-22043). The Industrial three stand in the
  last places of the second row.
- Numbers: 12 population, build limit 17, 120 wood, 1400 hitpoints, 12 build points, shelter for 3. The arrows with people inside are unchanged.
- Plot 5 x 5 m (obstruction 2.5), ground decal 7.5 x 7.5 m, the same picture as before.
- Garrison flag: on its own pole in the yard, 5.45 m high, about 0.8 m outside the plot. The model carries no cloth; the game hangs its flag on `bone_flag_civ`.

## Pages and intended shares

- `korean_shared_civic_industrial` (mata): walls, timber, windows and stone, shared with the Industrial buildings.
- Straw: `korean_house_age0_roofs` (matc), solid parts only, so no cut-out material. Grey tiles: `korean_house_grey` (matc and matd), 1024, the used parts of the
  castle's two roof pages moved together block by block. Jade tiles: the castle's own two pages.
- Texture limit: one page for each house, at most 2048 (owner, 26 December 2026). Discovery 2048, Colonial 1024, Industrial none of its own; the shared pages do not count.
- `korean_shared_props_r6` (matf): jars, straw, lanterns. `korean_shared_matc_r65` (matg): fresh timber of the building sites. `matz`: the vanilla break page, damaged only.
- `korean_house_walls`, `korean_house_roofs`, `korean_house_age0_walls`: used by no model any more. The files stay until the owner agrees to remove them.

## Owner decisions

- 26 December 2026: a family house only; more people, a lower limit, a slightly higher price; no manual upgrades.
- 26 December 2026: three calm houses on a square plan, a little bigger than the first Hanok, with a flag pole for the garrison flag; the same ground picture, scaled up.
- 26 December 2026: each age is a different building, not a new skin. House C Industrial keeps the shape of the Colonial one and is richer; its painted ridge is straight.
- 26 December 2026: these nine houses go into the game.
- 26 December 2026: one texture page for each house, at most 2048.

## Known false positives

- `handedness`: the profiles set their own `min_fraction` with the measured value and the reason. Tile, timber and window strips are reused mirrored. The straw is folded in the middle of every slope
  so that it has no seam; there this check says nothing and the frozen texture coordinates guard the model.
- The three straw materials ignore the alpha of the straw page on purpose (`tests/test_koreans.py`, `test_materials_keep_their_source_materialdef`).

## Open

- First game test: destruction, building site, flag, placement side by side, the three new buttons of the test wagon, straw and tiles on grass, snow and sand.
- The unit icon still shows the first House B.
- The computer player builds no Hanok, and city maps forbid houses to Koreans (`AUDIT.md`, F1). Both were so before.
