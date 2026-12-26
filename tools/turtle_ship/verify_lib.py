import numpy as np
from gr2_read import Gr2; from gr2_dump import refs
def skel(p): g=Gr2(p); return g.crc_check(),g.array(refs(g,g.root()['Skeletons'])[0][0]['Bones'])
def keys(clip,S,N):
    K={};c=None
    for l in open(f'{S}/rt/{N}_{clip}.gxo'):
        if l[0]=='c' and l[1]==' ': c=l.split('"')[1]; K[c]=[]
        elif l[0]=='k': K[c].append([float(x) for x in l.split()[1:]])
    return {k:np.array(v) for k,v in K.items()}
