"""Game records of the Panokseon and the Sahuseon (owner 2026-12-25): "it's basically Korean version of Chinese Fuchuan, so
give it same stats, also improvement tech - remove Tekkousen and Fune from Korean Dock. Fune will then be replaced by the
new ship ... same stats as Chinese junk ... create abilities, portrait, icon and random ship names based on historical names".

Every number is copied from the vanilla Fuchuan, War Junk and Exalted Fuchuan in the game archives; nothing is balanced here.
Rewrites its own records in place, so it can run again after a game patch.

    python tools/korean_navy/records.py            # then: python tools/build.py && python -m pytest tests -q
"""
import re
import sys
from pathlib import Path

K = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(K / 'tools/turtle_ship'))
import records as r  # noqa: E402

BIG, SMALL, EXALTED = 'zpKoreanPanokseon', 'zpKoreanSahuseon', 'zpExaltedKoreanPanokseon'
# own unit: (vanilla unit, id, art folder, first string id, ship replaced, {dock: button of the replaced ship})
SHIPS = {
    BIG: ('ypFuchuan', '22031', 'korean_panokseon', 600162, 'ypTekkousen', {'YPDockAsian': (0, 3), 'zpDrydock': (1, 3)}),
    SMALL: ('ypWarJunk', '22032', 'korean_sahuseon', 600166, 'ypFune', {'YPDockAsian': (0, 1), 'zpDrydock': (1, 1)}),
}
OFF = ('ypAtakabune', ('YPDockAsian', 'zpDrydock'))              # "remove Atakebune from Korean Dock", nothing in its place
UPGRADE_SLOT = (1, 3)                                             # the Exalted Tekkousen's button in the Asian dock
# the Korean land units on the Atakabune's buttons (the Fuchuan trains the Chinese banner armies)
TRAINS = ((0, 'zpGakgung'), (1, 'zpJangchang'), (2, 'zpJochong'), (4, 'zpKoreanLancer'), (5, 'zpKoreanHorseArcher'))
# Yi Sun-sin's reports name a panokseon after the naval post it came from: his command ship and the posts of Jeolla and
# Gyeongsang. The scouts carry the places of the 1592-1598 naval campaign.
NAMES = {
    BIG: ('Daejangseon', 'Jwasuyeong', 'Usuyeong', 'Tongyeong', 'Yeosu', 'Sado', 'Yeodo', 'Nokdo', 'Balpo', 'Heungyang',
          'Nagan', 'Boseong', 'Gwangyang', 'Gadeok'),
    SMALL: ('Happo', 'Jeokjinpo', 'Danghangpo', 'Yulpo', 'Ungpo', 'Busanpo', 'Jangmunpo', 'Byeokpajin', 'Eoranpo',
            'Jeolido', 'Gogeumdo', 'Geojedo', 'Namhae', 'Wando'),
}
NAME_IDS = {BIG: range(600173, 600187), SMALL: range(600187, 600201)}
STRINGS = {
    600162: 'Panokseon', 600163: 'Panokseon (Korean)',
    600164: 'Panokseon. Large Korean warship with broadside cannons that trains units. Good against ships and buildings.',
    600165: 'Panokseon. Large warship that trains units',
    600166: 'Sahuseon', 600167: 'Sahuseon (Korean)',
    600168: 'Sahuseon. Light Korean scout ship that fights, transports units and gathers from fish and whales.',
    600169: 'Sahuseon. Light warship that can fish',
    600170: 'Exalted Panokseons', 600171: 'Exalted Panokseon', 600172: 'Imperial upgrade for Panokseons.',
}
for _n, _ids in NAME_IDS.items():
    STRINGS.update(zip(_ids, NAMES[_n], strict=True))


def proto(name):
    van, uid, art, text, _, _ = SHIPS[name]
    u = re.search(r'<unit id="\d+" name="%s">.*?</unit>' % van, r.vanilla('data/protoy.xml.xmb'), re.S).group(0)
    pic = ['resources', 'art', 'units', art]
    for tag, value in (('dbid', uid), ('displaynameid', text), ('editornameid', text + 1), ('rollovertextid', text + 2),
                       ('shortrollovertextid', text + 3), ('animfile', r.BS.join(['units', art, art + '.xml'])),
                       ('icon', r.BS.join(pic + [art + '_icon.png'])), ('portraiticon', r.BS.join(pic + [art + '_portrait.png']))):
        u = r.one('<%s>[^<]*</%s>' % (tag, tag), '<%s>%s</%s>' % (tag, value, tag), u)
    u = r.one(r'<unit id="\d+" name="%s">' % van, '<unit id="%s" name="%s">' % (uid, name), u)
    u = r.one(r'\n[^\n]*<contain [^>]*indelay="1.5"[^>]*>AbstractArtillery</contain>', '', u)      # AoP does it to every warship
    if '<train ' in u:
        k = u.index('<train ')
        u = re.sub(r'<train [^>]*>[^<]*</train>\s*', '', u)
        u = u[:k] + ''.join('<train row="0" page="0" column="%d">%s</train>\n    ' % t for t in TRAINS) + u[k:]
    return u


def data(kind, amount, target, relativity='Absolute'):
    return ('      <effect type="Data" amount="%s" subtype="%s" relativity="%s">\n        <target type="ProtoUnit">%s</target>\n'
            '      </effect>\n' % (amount, kind, relativity, target))


def status(state, tech):
    return '      <effect type="TechStatus" status="%s">%s</effect>\n' % (state, tech)


def techs():
    t = re.search(r'<tech name="YPExaltedFuchuan".*?</tech>', r.vanilla('data/techtreey.xml.xmb'), re.S).group(0)
    for a, b in (('name="YPExaltedFuchuan"', 'name="%s"' % EXALTED), ('<dbid>4172<', '<dbid>60053<'), ('>62364<', '>600170<'),
                 ('>62363<', '>600172<'), ('newname="63616"', 'newname="600171"')):
        assert t.count(a) == 1, a
        t = t.replace(a, b)
    t = '  ' + t.replace('ypFuchuan', BIG) + '\n'
    off = data('Enable', '0.00', BIG) + status('unobtainable', EXALTED)
    return (t + r.shadow(BIG + 'PostImperial', 60054, 'ypPostImperialJapanese', status('active', EXALTED))
            + r.shadow('zpKoreanNavyForbidStandard', 60055, r.FORBID[0], off + data('Enable', '0.00', SMALL))
            + r.shadow('zpKoreanNavyForbidBig', 60056, r.FORBID[1], off + data('BuildLimit', '-3.00', SMALL)))


def unlock():
    """Effects of zpKoreanUnits: Tekkousen and Fune off with their buttons and upgrade, our two ships on those buttons.
    The Atakabune goes without a replacement. Every home city card stays."""
    out = ''
    for name, (_, _, _, _, gone, docks) in SHIPS.items():
        out += data('Enable', '0.00', gone) + data('Enable', '1.00', name)
        for dock, slot in docks.items():
            out += r.remove('proto', gone, dock) + r.add('proto', name, slot, dock)
    out += data('Enable', '0.00', OFF[0]) + ''.join(r.remove('proto', OFF[0], dock) for dock in OFF[1])
    out += status('unobtainable', 'YPExaltedTekkousen') + r.remove('tech', 'YPExaltedTekkousen', 'YPDockAsian')
    out += status('obtainable', EXALTED) + r.add('tech', EXALTED, UPGRADE_SLOT, 'YPDockAsian')
    return out + ''.join(status('obtainable', t) for t in (BIG + 'PostImperial', 'zpKoreanNavyForbidStandard', 'zpKoreanNavyForbidBig'))


def block(text, tag, body, at, indent):
    """our marked block: replaced when present, else put in at index `at`"""
    a, z = '%s<!-- BEGIN %s -->\n' % (indent, tag), '%s<!-- END %s -->\n' % (indent, tag)
    if a in text:
        i, j = text.index(a) + len(a), text.index(z)
        return text[:i] + body + text[j:]
    return text[:at] + a + body + z + text[at:]


def main():
    p = r.read('data/protomods.xml')
    end = p.index('</unit>', p.index('name="zpKoreanTurtleShip"')) + len('</unit>\n')
    p = block(p, 'korean navy', ''.join('  %s\n' % proto(n) for n in SHIPS), end, '  ')
    r.write('data/protomods.xml', p)

    t = r.read('data/techtreemods.xml')
    m = re.search(r'<tech name="zpKoreanUnits".*?</tech>', t, re.S)
    units = m.group(0)
    units = block(units, 'korean navy', unlock(), units.rindex('    </effects>'), '      ')
    t = t[:m.start()] + units + t[m.end():]
    r.write('data/techtreemods.xml', block(t, 'korean navy techs', techs(), t.rindex('</techtreemods>'), '  '))

    van = r.vanilla('data/abilities/abilities.xml.xmb')
    body = ''
    for name, (model, *_rest) in SHIPS.items():
        inner = re.search(r'<%s>(.*?)</%s>' % (model.lower(), model.lower()), van, re.S | re.I).group(1)
        body += '  <%s>%s</%s>\n' % (name.lower(), inner, name.lower())
    a = r.read('data/abilities/abilitymods.xml')
    r.write('data/abilities/abilitymods.xml', block(a, 'korean navy: the vanilla Fuchuan and War Junk abilities', body,
                                                    a.rindex('</abilitymods>'), '  '))
    n = r.read('data/randomnamemods.xml')
    body = ''.join('  <protounit>%s<civ>Default%s</civ></protounit>\n'
                   % (s, ''.join('<title>%d</title>' % i for i in ids)) for s, ids in NAME_IDS.items())
    r.write('data/randomnamemods.xml', block(n, 'korean navy', body, n.rindex('</randomnamemods>'), '  '))
    s = r.read('data/strings/english/stringmods.xml')
    for i, text in STRINGS.items():
        line = '<string _locid="%d">%s</string>' % (i, text)
        if '_locid="%d"' % i in s:
            s = r.one(r'<string _locid="%d">[^<]*</string>' % i, line, s)
        else:
            j = s.index('\n', s.index('_locid="%d"' % (i - 1))) + 1
            s = s[:j] + '      ' + line + '\n' + s[j:]
    r.write('data/strings/english/stringmods.xml', s)
    voice = r.read('sound/zpkoreanturtleship_snds.xml')
    for name in SHIPS:
        r.write('sound/%s_snds.xml' % name.lower(), voice.replace('zpKoreanTurtleShip', name))
    print('records written')


if __name__ == '__main__':
    main()
