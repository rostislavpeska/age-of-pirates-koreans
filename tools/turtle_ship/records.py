"""Game records of the Turtle Ship (owner 2026-12-24): "same abilities and similar stats as monitor rather than ironclad
(slightly weaker but +1 build limit) and buildable from Age 3 but the long range ability unlocks in Age 4", with two own
upgrades: Industrial "making the Turtle ship equal to Monitor" and Imperial "miroring the imperial monitor".

Every number comes from the vanilla Monitor read from the game archives; WEAKER is the only balance knob:
Monitor x 0.80, x 1.25 (the vanilla Ship's Howitzers step) = Monitor, x 1.50 (Imperial Monitors).
Rewrites its own records in place, so it can run again after a game patch.

    python tools/turtle_ship/records.py            # then: python tools/build.py && python -m pytest tests -q
"""
import re
import sys
from pathlib import Path

K = Path(__file__).resolve().parents[2]
AOP = K.parent / 'age-of-pirates'
sys.path.insert(0, str(AOP / '.claude/skills/aoe3de-bar-archives/scripts'))
import bartool  # noqa: E402

NAME, UID, WEAKER, STEP, BUILD_LIMIT = 'zpKoreanTurtleShip', '22030', 0.80, 1.25, 3
HEAVY, IMPERIAL = 'zpHeavyKoreanTurtleShip', 'zpImperialKoreanTurtleShip'
FORBID = ('zpForbidStandardWarshipdShadow', 'zpForbidBigWarshipdShadow')      # AoP maps without (big) warships
MONITOR_TECHS = ('ShipHowitzers', 'ImperialMonitors', 'ypImperialMonitors', 'DEImperialMonitors')
# dock: the Monitor's own slots (page, column) - ship, upgrade buttons present there, Ship's Howitzers, Imperial Monitors
DOCKS = {
    'YPDockAsian': ((0, 4), MONITOR_TECHS[:3], (1, 5), (1, 4)),
    'dePort': ((0, 4), MONITOR_TECHS[:2], (1, 6), (1, 4)),
    'Dock': ((0, 4), MONITOR_TECHS, (1, 4), (1, 4)),
    'zpDrydock': ((1, 4), (), None, None),                                    # AoP map dock, ships only
}
BS = chr(92)
INDEX = bartool.build_index(bartool.find_game_dir())
STRINGS = {
    600138: 'Turtle Ship. Armored Korean mortar ship, good at bombarding buildings at great range. Fires from both sides.',
    600139: 'Turtle Ship. Armored mortar ship',
    600140: 'Heavy Turtle Ships', 600141: 'Heavy Turtle Ship',
    600142: 'Turtle Ship attack and hitpoints increased.',
    600143: 'Imperial Turtle Ships', 600144: 'Imperial Turtle Ship',
    600145: 'Imperial upgrade for Turtle Ships.',
}
# Random ship names (owner 2026-12-24: "add some Korean random ship names"): the three turtle ships of Yi Sun-sin's
# 1592 fleet (headquarters, Bangdap, Suncheon), his battles and title, then dragons and the Black Tortoise.
SHIP_NAMES = ('Yeong Gwiseon', 'Bangdap Gwiseon', 'Suncheon Gwiseon', 'Sacheon', 'Dangpo', 'Okpo', 'Hansan', 'Angolpo',
              'Myeongnyang', 'Noryang', 'Chungmu', 'Cheongnyong', 'Hwangnyong', 'Haeryong', 'Hyeonmu', 'Geobukseon')
NAME_IDS = range(600146, 600146 + len(SHIP_NAMES))
STRINGS.update(zip(NAME_IDS, SHIP_NAMES))


def vanilla(path):
    return bartool.decode(bartool.read_entry(INDEX[path]), True, 'lf')[0].decode('utf-8-sig')


def read(rel):
    return (K / rel).read_bytes().decode('utf-8-sig').replace('\r\n', '\n')


def write(rel, text):
    (K / rel).write_bytes(text.replace('\n', '\r\n').encode('utf-8'))


def one(pattern, new, text):
    out, n = re.subn(pattern, lambda m: new, text, flags=re.S)
    assert n == 1, (pattern, n)
    return out


def proto():
    u = re.search(r'<unit id="\d+" name="Monitor">.*?</unit>', vanilla('data/protoy.xml.xmb'), re.S).group(0)
    for tag, value in (('dbid', UID), ('displaynameid', '600136'), ('editornameid', '600137'),
                       ('animfile', BS.join(['units', 'korean_turtle_ship', 'korean_turtle_ship.xml'])),
                       ('icon', BS.join(['resources', 'art', 'units', 'korean_turtle_ship', 'korean_turtle_ship_icon.png'])),
                       ('portraiticon', BS.join(['resources', 'art', 'units', 'korean_turtle_ship',
                                                 'korean_turtle_ship_portrait.png'])),
                       ('rollovertextid', '600138'), ('shortrollovertextid', '600139'),
                       ('buildlimit', str(BUILD_LIMIT)), ('allowedage', '2'), ('tactics', NAME.lower() + '.tactics')):
        u = one('<%s>[^<]*</%s>' % (tag, tag), '<%s>%s</%s>' % (tag, value, tag), u)
    u = one(r'<unit id="\d+" name="Monitor">', '<unit id="%s" name="%s">' % (UID, NAME), u)
    u = one(r'\n[^\n]*<contain [^>]*indelay="1.5"[^>]*>AbstractArtillery</contain>', '', u)     # AoP does it to every warship
    return re.sub(r'<(initialhitpoints|maxhitpoints|damage|damagecap)>([\d.]+)<',
                  lambda m: '<%s>%.4f<' % (m.group(1), float(m.group(2)) * WEAKER), u)


def tactics():
    """The Monitor's tactics; its shells leave the twelve side cannons (muzzle bones), as the Ironclad's bombardment does."""
    t = vanilla('data/tactics/bombardship.tactics.xmb')
    out, n = re.subn(r'<type>Attack</type>', '<type>BroadsideAttack</type>', t)
    assert n == 3, n
    return out.replace('<anim>RangedAttack</anim>', '<anim>Idle</anim>').replace('<anim>BombardAttack</anim>', '<anim>Idle</anim>')


def upgrade(name, dbid, title, unit, text, icon, cost, amount, prereqs):
    pre = ''.join('      <techstatus status="Active">%s</techstatus>\n' % p for p in prereqs)
    data = ''.join('      <effect type="Data" amount="%.2f" subtype="%s"%s relativity="BasePercent">\n'
                   '        <target type="ProtoUnit">%s</target>\n      </effect>\n' % (amount, s, x, NAME)
                   for s, x in (('Damage', ' allactions="1"'), ('Hitpoints', '')))
    return ('  <tech name="%s" type="Normal">\n    <dbid>%d</dbid>\n    <displaynameid>%d</displaynameid>\n'
            '    <cost resourcetype="Wood">%d.0000</cost>\n    <cost resourcetype="Gold">%d.0000</cost>\n'
            '    <researchpoints>30.0000</researchpoints>\n    <status>UNOBTAINABLE</status>\n    <icon>%s</icon>\n'
            '    <rollovertextid>%d</rollovertextid>\n    <flag>UpgradeTech</flag>\n    <flag>CountsTowardMilitaryScore</flag>\n'
            '    <prereqs>\n%s    </prereqs>\n    <effects>\n%s'
            '      <effect type="SetName" proto="%s" culture="none" newname="%d" />\n    </effects>\n  </tech>\n'
            % (name, dbid, title, cost, cost, BS.join(['resources', 'images', 'icons', 'techs'] + icon), text, pre, data, NAME, unit))


def shadow(name, dbid, prereq, effect):
    return ('  <tech name="%s" type="Normal">\n    <dbid>%d</dbid>\n    <researchpoints>0.0000</researchpoints>\n'
            '    <status>UNOBTAINABLE</status>\n    <flag>Shadow</flag>\n    <prereqs>\n'
            '      <techstatus status="Active">%s</techstatus>\n    </prereqs>\n    <effects>\n%s    </effects>\n  </tech>\n'
            % (name, dbid, prereq, effect))


def add(kind, name, slot, dock):
    return ('      <effect type="CommandAdd" %s="%s" page="%d" column="%d">\n        <target type="ProtoUnit">%s</target>\n'
            '      </effect>\n' % (kind, name, slot[0], slot[1], dock))


def remove(kind, name, dock):
    return ('      <effect type="CommandRemove" %s="%s">\n        <target type="ProtoUnit">%s</target>\n      </effect>\n'
            % (kind, name, dock))


def techs():
    act = '      <effect type="TechStatus" status="active">%s</effect>\n'
    off = ('      <effect type="Data" amount="0.00" subtype="Enable" relativity="Absolute">\n'
           '        <target type="ProtoUnit">%s</target>\n      </effect>\n' % NAME)
    off += ''.join('      <effect type="TechStatus" status="unobtainable">%s</effect>\n' % x for x in (HEAVY, IMPERIAL))
    # AoP's Civil War upgrade puts its Ironclad on the Monitor's button (page 0, column 4): the ship moves to the free column 9
    move = ''.join(remove('proto', NAME, d) + add('proto', NAME, (0, 9), d) for d in ('YPDockAsian', 'dePort'))
    return (upgrade(HEAVY, 60046, 600140, 600141, 600142, ['ship_howitzers', 'ship_howitzers.png'], 400, STEP, ['Industrialize'])
            + upgrade(IMPERIAL, 60047, 600143, 600144, 600145, ['imperial_navy', 'imperial_navy.png'], 1500, 1.5,
                      [HEAVY, 'Imperialize'])
            + shadow(NAME + 'PostIndustrial', 60048, 'ypPostIndustrialJapanese', act % HEAVY)
            + shadow(NAME + 'PostImperial', 60049, 'ypPostImperialJapanese', act % IMPERIAL)
            + shadow(NAME + 'ForbidStandard', 60050, FORBID[0], off) + shadow(NAME + 'ForbidBig', 60051, FORBID[1], off)
            + shadow(NAME + 'CivilWar', 60052, 'zpCivilWarIronclads', move))


def unlock():
    """Effects of zpKoreanUnits. Owner 2026-12-24: "Disable Monitor for Koreans - and also the monitor related techs ...
    same class civ specific replacement rather than additional ship": the ship and its two upgrades take the Monitor's own
    buttons in every dock; the Monitor is off, its upgrades unobtainable and all their buttons removed (the removal holds
    even when a start tech enables them again). Home city cards stay as they are (owner)."""
    got = '      <effect type="TechStatus" status="obtainable">%s</effect>\n'
    enable = ('      <effect type="Data" amount="%s" subtype="Enable" relativity="Absolute">\n'
              '        <target type="ProtoUnit">%s</target>\n      </effect>\n')
    out = enable % ('0.00', 'Monitor') + enable % ('1.00', NAME)
    out += ''.join('      <effect type="TechStatus" status="unobtainable">%s</effect>\n' % t for t in MONITOR_TECHS)
    out += got % HEAVY + got % IMPERIAL
    for dock, (ship, gone, heavy, imperial) in DOCKS.items():
        out += remove('proto', 'Monitor', dock) + ''.join(remove('tech', t, dock) for t in gone) + add('proto', NAME, ship, dock)
        out += (add('tech', HEAVY, heavy, dock) if heavy else '') + (add('tech', IMPERIAL, imperial, dock) if imperial else '')
    return out + ''.join(got % (NAME + s) for s in ('PostIndustrial', 'PostImperial', 'ForbidStandard', 'ForbidBig', 'CivilWar'))


def main():
    p = read('data/protomods.xml')
    write('data/protomods.xml', one(r'<unit id="%s" name="%s">.*?</unit>' % (UID, NAME), proto(), p))
    write('data/tactics/%s.tactics' % NAME.lower(), tactics())
    t = read('data/techtreemods.xml')
    m = re.search(r'<tech name="zpKoreanUnits".*?</tech>', t, re.S)
    units = m.group(0)
    k = units.rindex('    </effects>')
    if 'BEGIN turtle ship' in units:
        units = one(r'(?<=<!-- BEGIN turtle ship -->\n).*?(?=      <!-- END turtle ship -->)', unlock(), units)
    else:
        units = units[:k] + '      <!-- BEGIN turtle ship -->\n' + unlock() + '      <!-- END turtle ship -->\n' + units[k:]
    t = t[:m.start()] + units + t[m.end():]
    if 'BEGIN turtle ship techs' in t:
        t = one(r'(?<=<!-- BEGIN turtle ship techs -->\n).*?(?=  <!-- END turtle ship techs -->)', techs(), t)
    else:
        i = t.rindex('</techtreemods>')
        t = t[:i] + '  <!-- BEGIN turtle ship techs -->\n' + techs() + '  <!-- END turtle ship techs -->\n' + t[i:]
    write('data/techtreemods.xml', t)
    a = read('data/abilities/abilitymods.xml')
    tag = NAME.lower()
    rof = re.search(r'<monitor>\s*<ability>PowerLongRange<rof>(\d+)</rof>', vanilla('data/abilities/abilities.xml.xmb'), re.I).group(1)
    a = one(r'<%s>.*?</%s>' % (tag, tag), '<%s>\n    <ability>PowerLongRange<tech>Industrialize</tech>\n      <rof>%s</rof>\n'
            '    </ability>\n  </%s>' % (tag, rof, tag), a)
    write('data/abilities/abilitymods.xml', a.replace('the vanilla xpIronclad abilities that apply here',
                                                      "the Monitor's long-range shot, from the Industrial Age on"))
    r = read('data/randomnamemods.xml')
    write('data/randomnamemods.xml', one(r'(?<=<protounit>%s<civ>Default).*?(?=</civ>)' % NAME,
                                         ''.join('<title>%d</title>' % i for i in NAME_IDS), r))
    s = read('data/strings/english/stringmods.xml')
    for i, text in STRINGS.items():
        line = '<string _locid="%d">%s</string>' % (i, text)
        if '_locid="%d"' % i in s:
            s = one(r'<string _locid="%d">[^<]*</string>' % i, line, s)
        else:
            j = s.index('\n', s.index('_locid="%d"' % (i - 1))) + 1
            s = s[:j] + '      ' + line + '\n' + s[j:]
    write('data/strings/english/stringmods.xml', s)
    print('records written')


if __name__ == '__main__':
    main()
