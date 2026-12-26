"""The turtle ship: a slightly weaker Monitor with one more allowed, on its own Korean model (owner 2026-12-24)."""
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from test_koreans import OWN_FIELDS, _canon, _vanilla

K = Path(__file__).resolve().parents[1]
ART = K / 'art/units/korean_turtle_ship'
NAME = 'zpKoreanTurtleShip'


def _ours():
    return next(u for u in ET.parse(K / 'data/protomods.xml').getroot().iter('unit') if u.get('name') == NAME)


def _vanilla_monitor():
    return next(u for u in ET.fromstring(_vanilla('data/protoy.xml.xmb')).findall('unit') if u.get('name') == 'Monitor')


def _techs():
    return {t.get('name'): t for t in ET.parse(K / 'data/techtreemods.xml').getroot().iter('tech')}


def _attacks(u):
    return {a.findtext('name'): a for a in u.findall('protoaction')}


def test_turtle_ship_is_a_slightly_weaker_monitor():
    """Owner: "similar stats as monitor (slightly weaker but +1 build limit) and buildable from Age 3"."""
    ours, van = _ours(), _vanilla_monitor()
    own = OWN_FIELDS | {'tactics', 'protoaction', 'initialhitpoints', 'maxhitpoints', 'buildlimit', 'allowedage'}
    a = [_canon(c) for c in ours if c.tag not in own]
    b = [_canon(c) for c in van if c.tag not in own]
    assert [c for c in a if c not in b] == []
    dropped = [c for c in b if c not in a]                      # AoP takes the slow artillery loading off every warship
    assert len(dropped) == 1 and 'artillery' in str(dropped[0]).lower(), dropped
    assert float(ours.findtext('maxhitpoints')) == .8 * float(van.findtext('maxhitpoints')) == 960
    assert int(ours.findtext('buildlimit')) == int(van.findtext('buildlimit')) + 1 == 3
    assert ours.findtext('allowedage') == '2'                   # 0 = Exploration, 2 = Fortress (Age 3)
    assert set(_attacks(ours)) == set(_attacks(van)) == {'MortarAttack', 'MortarAttackContained', 'LongRangeAttack'}
    for name, x in _attacks(ours).items():
        y = _attacks(van)[name]
        for p, q in zip(x, y, strict=True):
            scale = .8 if p.tag in ('damage', 'damagecap') else 1
            assert p.tag == q.tag and p.attrib == q.attrib
            assert p.text == q.text or float(p.text) == scale * float(q.text), (name, p.tag)


def test_turtle_ship_fires_the_monitor_shells_from_its_side_cannons():
    acts = {a.findtext('name'): a for a in ET.parse(K / 'data/tactics/zpkoreanturtleship.tactics').getroot().findall('action')}
    anims = {(a.text or '').strip() for a in ET.parse(ART / 'korean_turtle_ship.xml').getroot().findall('anim')}
    for name in _attacks(_ours()):
        assert acts[name].findtext('type') == 'BroadsideAttack' and acts[name].findtext('projectile') == 'MortarShell'
        assert acts[name].findtext('anim') in anims
    bones = [b.text for b in ET.parse(ART / 'korean_turtle_ship.xml').getroot().findall('definebone') if 'muzzle' in b.text]
    assert len(bones) == 12


def test_sail_cloth_has_its_own_child_bones_in_both_models():
    """Owner: the cloth shrinks, the bars keep their size; the scale key needs the mesh on a child bone."""
    cloth = [set(re.findall(rb'bone_sail_\w+_cloth', (ART / f).read_bytes()))
             for f in ('korean_turtle_ship.gr2', 'korean_turtle_ship_damaged.gr2')]
    assert cloth[0] == cloth[1] and len(cloth[0]) == 22


def test_turtle_ship_gets_a_random_korean_name():
    """Owner 2026-12-24: "add some Korean random ship names"; flags as every vanilla warship with a name."""
    strings = dict(re.findall(r'_locid="(\d+)">([^<]*)<', (K / 'data/strings/english/stringmods.xml').read_text(encoding='utf-8')))
    unit = next(u for u in ET.parse(K / 'data/protomods.xml').getroot().iter('unit') if u.get('name') == 'zpKoreanTurtleShip')
    assert {'HeroName1', 'HideBaseName'} <= {f.text for f in unit.findall('flag')}
    ids = next([t.text for t in p.iter('title')] for p in ET.parse(K / 'data/randomnamemods.xml').getroot().iter('protounit')
               if p.text.strip() == 'zpKoreanTurtleShip')
    names = [strings[i] for i in ids]
    assert len(names) == len(set(names)) == 16 and all(names) and 'Turtle Ship' not in names


def test_long_range_shot_unlocks_in_the_industrial_age():
    a = ET.parse(K / 'data/abilities/abilitymods.xml').getroot().find(NAME.lower())
    assert [(x.text.strip(), x.findtext('tech')) for x in a.findall('ability')] == [('PowerLongRange', 'Industrialize')]


def test_turtle_ship_upgrades_mirror_the_monitor():
    """Industrial: up to the plain Monitor. Imperial: the Imperial Monitors step."""
    techs, van = _techs(), {t.get('name'): t for t in ET.fromstring(_vanilla('data/techtreey.xml.xmb')).findall('tech')}

    def steps(t, target):
        return sorted((e.get('subtype'), float(e.get('amount'))) for e in t.iter('effect')
                      if e.get('type') == 'Data' and e.findtext('target') == target)
    for own, model, prereqs in (('zpHeavyKoreanTurtleShip', 'ShipHowitzers', ['Industrialize']),
                                ('zpImperialKoreanTurtleShip', 'ypImperialMonitors', ['zpHeavyKoreanTurtleShip', 'Imperialize'])):
        assert steps(techs[own], NAME) == steps(van[model], 'Monitor')
        assert [c.text for c in techs[own].findall('cost')] == [c.text for c in van[model].findall('cost')]
        assert [p.text for p in techs[own].iter('techstatus')] == prereqs
    assert abs(960 * 1.25 - float(_vanilla_monitor().findtext('maxhitpoints'))) < 1e-6


def test_turtle_ship_replaces_the_monitor_in_every_dock():
    """Owner 2026-12-24: "Disable Monitor for Koreans - and also the monitor related techs ... same class civ specific
    replacement rather than additional ship": same buttons, read from the game's own Monitor buttons."""
    techs = _techs()
    eff = list(techs['zpKoreanUnits'].iter('effect'))

    def cmds(kind):
        return {(e.findtext('target'), e.get('proto') or e.get('tech')): (e.get('page'), e.get('column'))
                for e in eff if e.get('type') == kind}
    added, removed = cmds('CommandAdd'), cmds('CommandRemove')
    own = {'Monitor': NAME, 'ShipHowitzers': 'zpHeavyKoreanTurtleShip', 'ImperialMonitors': 'zpImperialKoreanTurtleShip',
           'ypImperialMonitors': 'zpImperialKoreanTurtleShip'}
    units = ET.fromstring(_vanilla('data/protoy.xml.xmb')).findall('unit') + ET.parse(
        K.parent / 'age-of-pirates/data/protomods.xml').getroot().findall('unit')
    seen = set()
    for u in units:
        for c in u:
            if c.tag in ('train', 'tech') and c.text in own and not u.get('name').startswith('deSPC'):
                dock = u.get('name')
                seen.add(dock)
                assert (dock, c.text) in removed and added[dock, own[c.text]] == (c.get('page'), c.get('column')), (dock, c.text)
    assert seen == {'YPDockAsian', 'dePort', 'Dock', 'zpDrydock'}
    on = {e.findtext('target'): e.get('amount') for e in eff if e.get('subtype') == 'Enable'}
    assert on['Monitor'] == '0.00' and on[NAME] == '1.00'
    status = {e.text: e.get('status') for e in eff if e.get('type') == 'TechStatus'}
    assert {status[t] for t in ('ShipHowitzers', 'ImperialMonitors', 'ypImperialMonitors', 'DEImperialMonitors')} == {'unobtainable'}
    for suffix, prereq in (('PostIndustrial', 'ypPostIndustrialJapanese'), ('PostImperial', 'ypPostImperialJapanese'),
                           ('ForbidStandard', 'zpForbidStandardWarshipdShadow'), ('ForbidBig', 'zpForbidBigWarshipdShadow'),
                           ('CivilWar', 'zpCivilWarIronclads')):
        assert status[NAME + suffix] == 'obtainable' and [p.text for p in techs[NAME + suffix].iter('techstatus')] == [prereq]


def test_age_of_pirates_adds_no_effect_to_the_monitor_upgrades():
    """Owner: "the monitor techs I think also have some additional effects in Age of Pirates - check it". They have none
    today; if AoP ever changes them, this fails and the Turtle Ship upgrades must follow."""
    aop = {t.get('name') for t in ET.parse(K.parent / 'age-of-pirates/data/techtreemods.xml').getroot().iter('tech')}
    assert not aop & {'ShipHowitzers', 'ImperialMonitors', 'ypImperialMonitors'}


def test_turtle_ship_speaks_korean():
    """Owner 2026-12-24: "we don't have ship voice lines": the copied vanilla file listed no Koreans, so it was silent."""
    import wave
    sets = {s.get('name'): [f.get('filename') for f in s.iter('sound')]
            for s in ET.parse(K / 'sound/soundsetsde.mods.xml').getroot().iter('soundset')}
    root = ET.parse(K / 'sound/zpkoreanturtleship_snds.xml').getroot()
    by_type = {t.get('name'): [s.get('name') for s in t.iter('soundset')] for t in root.iter('soundtype')}
    assert by_type['Select'] == ['Korean_Soldier_Select'] and by_type['Exists'] == ['AmbienceShip']
    assert by_type['Acknowledge'] == ['zpKoreanShip_Acknowledge', 'zpKoreanShip_Attack']
    for name in by_type['Acknowledge']:
        assert len(sets[name]) == 3
        for f in sets[name]:
            with wave.open(str(K / 'sound' / f.replace(chr(92), '/'))) as w:
                assert (w.getnchannels(), w.getsampwidth(), w.getframerate()) == (1, 2, 44100)
                assert 1.0 < w.getnframes() / 44100 < 2.0


def test_turtle_ship_portrait_and_icon():
    from PIL import Image
    for tag, size in (('icon', 128), ('portraiticon', 512)):
        im = Image.open(K / 'data/wpfg' / _ours().findtext(tag).replace(chr(92), '/'))
        assert im.size == (size, size) and im.mode == 'RGBA'
        clear = [p for p in zip(*[iter(im.tobytes())] * 4) if p[3] < 60]
        assert clear and sorted(sum(p[:3]) for p in clear)[len(clear) // 2] > 3 * 130       # grey under the player colour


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
