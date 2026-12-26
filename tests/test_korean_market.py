"""The Korean Market (Discovery Age): the merged Asian trade_market animfile routes Korean players to the Korean Market from
age 1 while Japanese and Chinese players keep their vanilla markets, every file it names is installed, the alpha page is a
cutout, player colour is bound on both own pages, and the runtime XML is CRLF.

    python -m pytest tests -q
"""
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

K = Path(__file__).resolve().parents[1]
ART = K / "art"
MARKET = ART / "buildings" / "korean_market"
MERGED = ART / "buildings" / "asian_civs" / "trade_market" / "trade_market.xml"


def test_korean_market_runtime_files_are_crlf():
    for name in ("korean_market.xml", "korean_market.material", "korean_market_con.material", "korean_market_damaged.material"):
        data = (MARKET / name).read_bytes()
        assert b"\r\n" in data and b"\n" not in data.replace(b"\r\n", b""), f"{name}: CRLF only"
    data = MERGED.read_bytes()
    assert b"\n" not in data.replace(b"\r\n", b""), "merged trade_market.xml: CRLF only"


def test_every_model_and_texture_the_market_names_is_installed():
    text = (MARKET / "korean_market.xml").read_text(encoding="utf-8")
    for ref in set(re.findall(r"buildings\\korean_market\\(\w+)", text)):
        assert (MARKET / f"{ref}.gr2").is_file(), ref
    assert (MARKET / "korean_market_damaged.hkt").is_file()
    for m in MARKET.glob("*.material"):
        for path in re.findall(r'override="([^"]+)"', m.read_text(encoding="utf-8")):
            if path.startswith("buildings\\korean_"):
                assert (ART / (path.replace("\\", "/") + ".ddt")).is_file(), (m.name, path)


def test_player_colour_and_cutout_on_the_market_pages():
    text = (MARKET / "korean_market.material").read_text(encoding="utf-8")
    for mat in ("mata", "matb"):
        assert f'override="buildings\\korean_market\\textures\\korean_market_{mat}_Details"' in text, mat
    sub = re.search(r'<submaterial name="matb">\s*<materialdef name="([^"]+)"', text).group(1)
    assert sub == "default_cutout", sub                             # the 1024 carries the alpha surfaces (single-sided)


def test_korean_players_get_the_korean_market_from_age_1():
    root = ET.fromstring(MERGED.read_text(encoding="utf-8"))
    names = {(s.text or "").strip() for s in root.iter("submodel")}
    culture = next(lg for c in root.findall("component") for lg in c.findall("logic") if lg.find("japanese") is not None)
    tech = culture.find("japanese").find("logic")
    kids = [c.tag for c in tech]
    assert kids[-1] == "zpkoreanvisuals", kids                      # last child: wins while zpKoreanVisuals is active
    inner = tech.find("zpkoreanvisuals").find("logic")
    assert [c.tag for c in inner] == ["none", "industrialize"]      # Korean from the Discovery Age, Industrial look later
    for tier, prefix in (("none", "korean_market"), ("industrialize", "korean_market_industrial")):
        refs = [r.get("ref") for r in inner.find(tier).iter("submodelref")]
        assert refs == [prefix + "_construction_stage_01", prefix + "_construction_stage_02",
                        prefix + "_construction_stage_03", prefix + "_built"], tier
        assert set(refs) <= names
    vanilla_none = tech.find("none")                                # Japanese players keep the vanilla markets
    assert [r.get("ref") for r in vanilla_none.iter("submodelref")][-1] == "japanese_market_age_01"
    chinese = culture.find("chinese").find("logic")
    assert "zpkoreanvisuals" not in [c.tag for c in chinese]        # the Chinese branch is untouched


INDUSTRIAL = {"korean_consulate_industrial": (), "korean_market_industrial": ("matb",)}      # own cut-out pages


@pytest.mark.parametrize("name", sorted(INDUSTRIAL))
def test_the_industrial_pair_is_complete(name):
    """intact, damaged with Havok and construction; CRLF text files; every model and page they name; player colour"""
    folder = ART / "buildings" / name
    for f in [folder / f"{name}.xml", *folder.glob("*.material")]:
        assert b"\n" not in f.read_bytes().replace(b"\r\n", b""), f"{f.name}: CRLF only"
    assert {p.name for p in folder.glob("*.material")} == {f"{name}{s}.material" for s in ("", "_con", "_damaged")}
    assert all((folder / f"{name}{s}").is_file() for s in (".gr2", "_con.gr2", "_damaged.gr2", "_damaged.hkt"))
    named = set(re.findall(r"buildings\\(korean_\w+)\\(\w+)<", (folder / f"{name}.xml").read_text(encoding="utf-8")))
    assert named == {(name, name + s) for s in ("", "_con", "_damaged")}
    for m in folder.glob("*.material"):
        text = m.read_text(encoding="utf-8")
        for path in re.findall(r'override="(buildings\\[^"]+)"', text):
            if "\\textures\\korean_" in path or "\\korean_" in path:
                assert (ART / (path.replace("\\", "/") + ".ddt")).is_file(), (m.name, path)
        assert 'override="buildings\\korean_shared\\textures\\korean_shared_civic_industrial_Details"' in text, m.name
        for mat in INDUSTRIAL[name]:
            if m.stem.endswith("_con"):                             # stalls and lanterns are props: never on a building site
                assert f'<submaterial name="{mat}">' not in text, (m.name, mat)
                continue
            assert re.search(rf'<submaterial name="{mat}">\s*<materialdef name="default(_doublesided)?_cutout"', text), (m.name, mat)
