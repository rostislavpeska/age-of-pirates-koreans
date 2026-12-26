"""The Panokseon (a Korean Fuchuan) and the Sahuseon (a Korean War Junk) take the Tekkousen's and the Fune's place (owner 2026-12-25)."""
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
from test_koreans import OWN_FIELDS, _canon, _vanilla

K = Path(__file__).resolve().parents[1]
BIG, SMALL = 'zpKoreanPanokseon', 'zpKoreanSahuseon'
SHIPS = {BIG: ('ypFuchuan', 'korean_panokseon', 12), SMALL: ('ypWarJunk', 'korean_sahuseon', 6)}
LAND = ['zpGakgung', 'zpJangchang', 'zpJochong', 'zpKoreanLancer', 'zpKoreanHorseArcher']
both = pytest.mark.parametrize('name', SHIPS)


def _units(path):
    return {u.get('name'): u for u in ET.parse(path).getroot().findall('unit')}


OURS = _units(K / 'data/protomods.xml')
VAN = {u.get('name'): u for u in ET.fromstring(_vanilla('data/protoy.xml.xmb')).findall('unit')}
TECHS = {t.get('name'): t for t in ET.parse(K / 'data/techtreemods.xml').getroot().iter('tech')}
EFFECTS = list(TECHS['zpKoreanUnits'].iter('effect'))


@both
def test_ship_has_the_chinese_ship_stats(name):
    """Owner: "it's basically Korean version of Chinese Fuchuan, so give it same stats"; the small one "same stats as Chinese junk"."""
    own = OWN_FIELDS | {'train'}
    ours, van = ([_canon(c) for c in u if c.tag not in own] for u in (OURS[name], VAN[SHIPS[name][0]]))
    assert [c for c in ours if c not in van] == []
    dropped = [c for c in van if c not in ours]                 # AoP takes the slow artillery loading off every warship
    assert len(dropped) <= 1 and all('artillery' in str(c).lower() for c in dropped), dropped
    assert OURS[name].get('id') == OURS[name].findtext('dbid')


def test_panokseon_trains_korean_land_units():
    assert [t.text for t in OURS[BIG].findall('train')] == LAND and OURS[SMALL].find('train') is None
    assert all(u in OURS for u in LAND)


def test_upgrade_is_the_exalted_fuchuan():
    van = next(t for t in ET.fromstring(_vanilla('data/techtreey.xml.xmb')).findall('tech') if t.get('name') == 'YPExaltedFuchuan')
    ours = TECHS['zpExaltedKoreanPanokseon']

    def text(t, *skip):
        return re.sub(r'\s+', '', ''.join(ET.tostring(c, 'unicode') for c in t if c.tag not in skip))
    skip = ('dbid', 'displaynameid', 'rollovertextid')
    a, b = text(ours, *skip), text(van, *skip).replace('ypFuchuan', BIG)
    assert re.sub(r'newname="\d+"', '', a, flags=re.I) == re.sub(r'newname="\d+"', '', b, flags=re.I)


def test_dock_buttons_change_hands():
    """The Fune and the Tekkousen leave every dock that trains them; our ships stand on exactly their buttons."""
    def cmds(kind):
        return {(e.findtext('target'), e.get('proto') or e.get('tech')): (e.get('page'), e.get('row'), e.get('column'))
                for e in EFFECTS if e.get('type') == kind}
    added, removed = cmds('CommandAdd'), cmds('CommandRemove')
    own = {'ypFune': SMALL, 'ypTekkousen': BIG, 'YPExaltedTekkousen': 'zpExaltedKoreanPanokseon'}
    docks = [VAN['YPDockAsian'], _units(K.parent / 'age-of-pirates/data/protomods.xml')['zpDrydock']]
    seen = set()
    for dock in docks:
        for c in dock:
            if c.tag in ('train', 'tech') and c.text in own:
                key = dock.get('name'), c.text
                seen.add(key)
                assert key in removed and added[key[0], own[c.text]][2] == c.get('column'), key
                assert added[key[0], own[c.text]][0] == c.get('page'), key
    assert {k for k in seen if k[0] == 'YPDockAsian'} == {('YPDockAsian', x) for x in own}
    assert {('zpDrydock', 'ypFune'), ('zpDrydock', 'ypTekkousen')} <= seen
    on = {e.findtext('target'): e.get('amount') for e in EFFECTS if e.get('subtype') == 'Enable'}
    assert (on['ypFune'], on['ypTekkousen'], on[BIG], on[SMALL]) == ('0.00', '0.00', '1.00', '1.00')
    status = {e.text: e.get('status') for e in EFFECTS if e.get('type') == 'TechStatus'}
    trains = {d.get('name') for d in docks for c in d if c.tag == 'train' and c.text == 'ypAtakabune'}
    assert trains == {'YPDockAsian', 'zpDrydock'} and on['ypAtakabune'] == '0.00'
    assert {d for d, u in removed if u == 'ypAtakabune'} == trains
    assert status['YPExaltedTekkousen'] == 'unobtainable' and status['zpExaltedKoreanPanokseon'] == 'obtainable'


@both
def test_random_names(name):
    strings = dict(re.findall(r'_locid="(\d+)">([^<]*)<', (K / 'data/strings/english/stringmods.xml').read_text(encoding='utf-8')))
    assert {'HeroName1', 'HideBaseName'} <= {f.text for f in OURS[name].findall('flag')}
    ids = next([t.text for t in p.iter('title')] for p in ET.parse(K / 'data/randomnamemods.xml').getroot().iter('protounit')
               if p.text.strip() == name)
    names = [strings[i] for i in ids]
    assert len(names) == len(set(names)) == 14 and all(names) and strings[OURS[name].findtext('displaynameid')] not in names


@both
def test_abilities_and_voices(name):
    van = ET.fromstring(_vanilla('data/abilities/abilities.xml.xmb'))
    theirs = next(e for e in van if e.tag.lower() == SHIPS[name][0].lower())
    ours = ET.parse(K / 'data/abilities/abilitymods.xml').getroot().find(name.lower())
    assert [_canon(c) for c in ours] == [_canon(c) for c in theirs] and len(ours)
    snd = ET.parse(K / 'sound' / f'{name.lower()}_snds.xml').getroot()
    assert snd.find('protounit').get('name') == name
    assert 'zpKoreanShip_Attack' in {s.get('name') for s in snd.iter('soundset')}


@both
def test_model_files_resolve_and_carry_the_player_colour(name):
    folder = SHIPS[name][1]
    art = K / 'art/units' / folder
    assert OURS[name].findtext('animfile') == '\\'.join(['units', folder, folder + '.xml'])
    for stem in (folder, folder + '_damaged'):
        subs = {s.get('name'): {t.get('name'): t.get('override') for t in s.iter('texture')}
                for s in ET.parse(art / (stem + '.material')).getroot().iter('submaterial')}
        assert any('Details' in t for t in subs.values()) and ('matz' in subs) == stem.endswith('_damaged')
        for tex in subs.values():
            for path in tex.values():
                assert (K / 'art' / (path.replace('\\', '/') + '.ddt')).is_file(), path
    anim = ET.parse(art / (folder + '.xml')).getroot()
    files = {(f.text or '').strip() for tag in ('file', 'model') for f in anim.iter(tag)}
    for f in (f for f in files if folder in f):
        assert (K / 'art' / (f.replace('\\', '/') + '.gr2')).is_file(), f
    anims = {(a.text or '').strip() for a in anim.findall('anim')}
    assert {'Idle', 'Walk', 'Death'} <= anims and ('GatherFish' in anims) == (name == SMALL)
    bones = [b.text for b in anim.findall('definebone')]
    assert sum('muzzle' in b for b in bones) == SHIPS[name][2]
    for stem in (folder, folder + '_damaged'):
        data = (art / (stem + '.gr2')).read_bytes()
        assert all(b.encode() in data for b in bones), stem


@both
def test_portrait_and_icon(name):
    from PIL import Image
    for tag, size in (('icon', 128), ('portraiticon', 512)):
        im = Image.open(K / 'data/wpfg' / OURS[name].findtext(tag).replace('\\', '/'))
        assert im.size == (size, size) and im.mode == 'RGBA'
        assert [p for p in zip(*[iter(im.tobytes())] * 4) if p[3] < 60], 'no player colour'
