"""Install the built art (models, clips, textures, materials with the player-colour map). Data records stay.
usage from this repo's root: python tools/turtle_ship/update.py WORKDIR"""
import sys,shutil,os
S=sys.argv[1]; bs=chr(92); N='korean_turtle_ship'; A=f'art/units/{N}'; T=A+'/textures'
for f in ('','_damaged','_idle','_walk'): shutil.copyfile(f'{S}/out/{N}{f}.gr2',f'{A}/{N}{f}.gr2')
MAPS={'A':('BaseColor','Normals','Masks'),'B':('BaseColor','Normals','Masks','Details')}      # Details.R = player colour: gun-port lattices and gable boards, all on page B
for m,ks in MAPS.items():
    for k in ks:
        d=f'{S}/dds/{N}_mat{m}_{k}.ddt'
        if os.path.exists(d): shutil.copyfile(d,f'{T}/{N}_mat{m}_{k}.ddt')
        else: assert os.path.exists(f'{T}/{N}_mat{m}_{k}.ddt'); print('installed texture kept:',m,k)
def mat(d,extra=()):   # extra: matz, the Ironclad's debris material, shows page B
    return '<material>\n'+''.join(f'  <submaterial name="mat{n}">\n    <materialdef name="{d}" />\n    <parameters>\n'+''.join(f'      <texture name="{k}" override="units{bs}{N}{bs}textures{bs}{N}_mat{m}_{k}" />\n' for k in ks)+'    </parameters>\n  </submaterial>\n' for n,m,ks in [(m.lower(),m,ks) for m,ks in MAPS.items()]+[(n,'B',MAPS['B']) for n in extra])+'</material>\n'
def w(p,t): open(p,'wb').write(t.replace('\n','\r\n').encode('utf-8'))
w(f'{A}/{N}.material',mat('default')); w(f'{A}/{N}_damaged.material',mat('destructible',('z',))); print('art updated')
