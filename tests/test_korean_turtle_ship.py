"""The turtle ship: the Ironclad's record on its own Korean model (owner 2026-12-24)."""
import xml.etree.ElementTree as ET
from pathlib import Path

from test_koreans import OWN_FIELDS, _canon, _vanilla

K = Path(__file__).resolve().parents[1]
ART = K / 'art/units/korean_turtle_ship'
NAME = 'zpKoreanTurtleShip'


def _ours():
    return next(u for u in ET.parse(K / 'data/protomods.xml').getroot().iter('unit') if u.get('name') == NAME)


def test_turtle_ship_is_the_ironclad_record():
    """Field for field, except AoP's own Ironclad change: artillery loads without the slow delay."""
    van = next(u for u in ET.fromstring(_vanilla('data/protoy.xml.xmb')).findall('unit') if u.get('name') == 'xpIronclad')
    a = [_canon(c) for c in _ours() if c.tag not in OWN_FIELDS]
    b = [_canon(c) for c in van if c.tag not in OWN_FIELDS]
    assert [c for c in a if c not in b] == []
    dropped = [c for c in b if c not in a]
    assert len(dropped) == 1 and 'artillery' in str(dropped[0]).lower(), dropped


def test_turtle_ship_files_resolve_and_carry_the_player_colour():
    for stem, names in (('korean_turtle_ship', {'mata', 'matb'}), ('korean_turtle_ship_damaged', {'mata', 'matb', 'matz'})):
        subs = {s.get('name'): {t.get('name'): t.get('override') for t in s.iter('texture')}
                for s in ET.parse(ART / (stem + '.material')).getroot().iter('submaterial')}
        assert set(subs) == names
        for tex in subs.values():
            for path in tex.values():
                assert (K / 'art' / (path.replace(chr(92), '/') + '.ddt')).is_file(), path
        assert all(('Details' in subs[n]) == (n != 'mata') for n in names)
    anim = ET.parse(ART / 'korean_turtle_ship.xml').getroot()
    files = {(f.text or '').strip() for f in anim.iter('file')} | {(f.text or '').strip() for f in anim.iter('model')}
    for f in (f for f in files if 'korean_turtle_ship' in f):
        assert (K / 'art' / (f.replace(chr(92), '/') + '.gr2')).is_file(), f
