"""Every Korean building ships with its test bed unit (owner 2026-10-11: "test bed must always be part of the package").

A zzTEST bench in data/protomods.xml loads the building's Korean animfile directly (no civ / age logic), so the model,
its construction stages and its destruction can be placed and tested in the editor or from zzTESTKoreanBuilderWagon.

Every age version is a pair (AGENTS.md rule 7, owner 2026-12-26): (a) the real game building evolves into it, a row in
korean_visuals.BUILDINGS or UPGRADES, and (b) it has its own separate bench. Either half alone fails here.

    python -m pytest tests -q
"""
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

K = Path(__file__).resolve().parents[1]
ART = K / "art"
sys.path.insert(0, str(K / "tools"))
import korean_visuals  # noqa: E402

PROTO = ET.fromstring((K / "data" / "protomods.xml").read_text(encoding="utf-8"))
BENCHES = {u.get("name"): u for u in PROTO.iter("unit") if (u.get("name") or "").startswith("zzTEST")}
WAGON = BENCHES.pop("zzTESTKoreanBuilderWagon")
# zpHouseKorean: House A, B and C, each in three ages; {bench: (the model it shows, the tech that switches the game building to it)}
HOUSES = {f"zzTESTKoreanHouse{age}{h}": (model.format(h.lower()), tech) for h in "ABC" for age, model, tech in (
    ("Age0", "buildings/korean_house/korean_house_{}_age0", "none"), ("", "buildings/korean_house/korean_house_{}", "colonialize"),
    ("Industrial", "buildings/korean_house_industrial/korean_house_industrial_{}", "industrialize"))}
# Home City viewers (5c4892c, 2026-10-16): editor-placed embellishments that show the Home City model, its backdrop and
# the vanilla China water. They are not buildings (no build points), so they are not on the builder wagon; the water
# loads a vanilla archive animfile.
def _is_viewer(u):
    return ((u.findtext("animfile") or "").lower().startswith("homecity\\")
            and "EmbellishmentClass" in {t.text for t in u.findall("unittype")})


# Unit benches stand on their own: placed in the editor or trained, never built by the wagon (tests/test_koreans.py)
UNIT_BENCHES = {n: BENCHES.pop(n) for n in [n for n, u in BENCHES.items()
                                            if "UnitClass" in {t.text for t in u.findall("unittype")}]}
VIEWERS = {n: BENCHES.pop(n) for n in [n for n, u in BENCHES.items() if _is_viewer(u)]}


def norm(path):
    return path.replace("\\", "/").lower().removeprefix("art/")


def game_tiers():
    """{the version's animfile: (the game building's animfile, the tech that switches it on)}"""
    out = {norm(b[2]): (b[1], b[5] if len(b) > 5 else "colonialize") for b in korean_visuals.BUILDINGS}
    out.update({norm(src): (game, tech) for game, tiers in korean_visuals.UPGRADES.items() for tech, src, _ in tiers})
    return out


def bench_animfiles():
    """[(the version's animfile, bench name)] without the houses: zpHouseKorean switches age and variant in its own file"""
    return [(norm(u.findtext("animfile")), n) for n, u in BENCHES.items() if not n.startswith("zzTESTKoreanHouse")]


def shipped_versions():
    """every installed building version: art/buildings/korean_<name>[_<age>]/korean_<name>[_<age>].xml"""
    return {norm(p.relative_to(K).as_posix()) for p in ART.glob("buildings/korean_*/korean_*.xml")
            if p.stem == p.parent.name and p.stem != "korean_house"}


def pair_problems(shipped, game, benches):
    """what is missing for (a) the real building that evolves into the version and (b) its own bench"""
    on_bench = {}
    for anim, name in benches:
        on_bench.setdefault(anim, []).append(name)
    out = []
    for v in sorted(set(shipped) | set(game) | set(on_bench)):
        if v not in game:
            out.append(f"{v}: no game building evolves into it (add it to UPGRADES or BUILDINGS in tools/korean_visuals.py)")
        if v not in on_bench:
            out.append(f"{v}: no zzTEST bench of its own (add one to the zzTEST block of data/protomods.xml)")
    return out


def test_every_age_version_has_its_game_building_and_its_own_bench():
    assert pair_problems(shipped_versions(), game_tiers(), bench_animfiles()) == []
    assert all(h in BENCHES for h in HOUSES)


def _models(node):
    """the finished, broken and building-site models below a node, without the scaffold and smoke of the game"""
    return {norm(e.text) for e in node.iter() if e.tag in ("file", "model") and "korean_house" in (e.text or "")}


@pytest.mark.parametrize("bench", sorted(HOUSES))
def test_every_hanok_has_its_age_in_the_game_building_and_its_own_bench(bench):
    """rule 7 for the house, which switches age AND variant in its own file: (a) the game building shows the model at its tech,
    (b) the bench shows the same three models and no other; both carry the numbers of the house"""
    model, tech = HOUSES[bench]
    three = {model, model + "_con", model + "_damaged"}
    own = ET.fromstring((ART / norm(BENCHES[bench].findtext("animfile"))).read_text(encoding="utf-8"))
    assert _models(own) == three and all((ART / (m + ".gr2")).is_file() for m in three)
    game = ET.fromstring((ART / "buildings/korean_house/korean_house.xml").read_text(encoding="utf-8"))
    subs = {(s.text or "").strip(): s for s in game.findall("submodel")}
    tiers = {t.tag: t for logic in game.iter("logic") if logic.get("type") == "Tech" for t in logic}
    assert list(tiers) == ["none", "colonialize", "industrialize"]
    shown = set().union(*(_models(subs[r.get("ref")]) for r in tiers[tech].iter("submodelref")))
    assert three <= shown, (bench, tech, sorted(shown))
    house = next(u for u in PROTO.iter("unit") if u.get("name") == "zpHouseKorean")
    for field in ("populationcapaddition", "obstructionradiusx", "obstructionradiusz", "maxhitpoints", "buildpoints", "cost", "deadreplacement"):
        assert BENCHES[bench].findtext(field) == house.findtext(field), (bench, field)


def test_the_pair_rule_notices_either_missing_half():
    versions = game_tiers()
    benches = [(v, "bench") for v in versions]
    assert pair_problems(set(versions), versions, benches) == []
    for version in versions:
        no_game = pair_problems(set(versions), {k: v for k, v in versions.items() if k != version}, benches)
        no_bench = pair_problems(set(versions), versions, [b for b in benches if b[0] != version])
        assert len(no_game) == 1 and no_game[0].startswith(version + ": no game building")
        assert len(no_bench) == 1 and no_bench[0].startswith(version + ": no zzTEST bench")


def test_benches_are_separate_and_show_one_version_only():
    ids = [u.get("id") for u in BENCHES.values()]
    assert len(ids) == len(set(ids))
    for anim, name in bench_animfiles():
        kinds = set(re.findall(r'<logic type="(\w+)"', (ART / anim).read_text(encoding="utf-8", errors="replace")))
        assert not kinds & {"Tech", "Culture"}, f"{name}: a bench shows its version directly, without age or civ logic"


@pytest.mark.parametrize("version", sorted(game_tiers()))
def test_the_game_building_shows_the_version(version):
    """the generated file really switches: marker branch -> the version's tech -> finished building -> this model"""
    game, tech = game_tiers()[version]
    path = Path(korean_visuals.AOP if game in korean_visuals.AOP_HOSTED else K) / game
    if not path.is_file():
        pytest.skip(f"{game} is hosted by Age of Pirates, which is not next to this add-on")
    root = ET.fromstring(path.read_text(encoding="utf-8"))
    tiers = [t for b in root.iter(korean_visuals.MARKER) for t in b.find("logic")]
    order = [t.tag for t in tiers]
    assert tech in order, f"{game}: the Korean branch has {order}, not {tech}"
    done = tiers[order.index(tech)].find("logic/p100/submodelref").get("ref")
    built = next(s for s in root.iter("submodel") if (s.text or "").strip() == done)
    files = {norm(f.text) for f in built.iter("file")}
    folder = os.path.dirname(version) + "/"
    assert any(f.startswith(folder) for f in files), f"{game} at {tech} shows {sorted(files)}, not {folder}"


def test_every_test_bed_resolves_and_is_buildable():
    trains = {t.text for t in WAGON.iter("train")}
    for name, u in BENCHES.items():
        anim = ART / norm(u.findtext("animfile"))
        assert anim.is_file(), f"{name}: animfile {anim} missing"
        assert name in trains, f"{name} is not on zzTESTKoreanBuilderWagon"
        assert u.findtext("dbid") == u.get("id"), name
        text = anim.read_text(encoding="utf-8", errors="replace")
        for ref in set(re.findall(r"<file>((?:buildings\\korean_|zbench_)[^<]+)</file>", text)):
            assert (ART / (norm(ref) + ".gr2")).is_file(), f"{name}: {ref}.gr2 missing"


def test_unit_benches_resolve():
    assert set(UNIT_BENCHES) == {"zzTESTPyeongonRider"}
    for name, u in UNIT_BENCHES.items():
        text = (ART / norm(u.findtext("animfile"))).read_text(encoding="utf-8")
        text += "".join((ART / norm(i)).read_text(encoding="utf-8") for i in re.findall(r"<include>(zbench_[^<]+)</include>", text))
        models = set(re.findall(r"<file>(units\\korean_[^<]+)</file>", text))
        assert len(models) == 2 and all((ART / (norm(m) + ".gr2")).is_file() for m in models), (name, models)


def test_home_city_viewers_resolve():
    assert {"zzTESTKoreanHomecityModel", "zzTESTKoreanHomecityBackdrop"} <= set(VIEWERS)
    for name, u in VIEWERS.items():
        anim = u.findtext("animfile")
        assert u.findtext("dbid") == u.get("id"), name
        if "\\korean\\" in anim.lower():                       # Korean files ship here; vanilla ones are archive paths
            assert (ART / norm(anim)).is_file(), f"{name}: animfile {anim} missing"


def test_dock_bench_places_like_a_dock():
    for bench in ("zzTESTKoreanDock", "zzTESTKoreanDockIndustrial"):
        d = BENCHES[bench]
        assert d.findtext("placementfile") == "dock.xml" and d.findtext("physicsinfo") == "dock"
        assert {"TieToWaterSurface", "SnapPlacement"} <= {f.text for f in d.iter("flag")}
