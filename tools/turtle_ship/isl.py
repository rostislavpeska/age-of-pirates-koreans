# label UV islands per page and classify them by colour (wood / not)
from glb import *
from PIL import Image, ImageDraw
from collections import defaultdict
Z=2048
def pages():
    T=defaultdict(list)
    for n in g['nodes']:
        if 'mesh' in n:
            for p in g['meshes'][n['mesh']]['primitives']:
                uv=acc(p['attributes']['TEXCOORD_0']); T[p['material']].append((n['name'],uv,acc(p['indices']).reshape(-1,3)))
    return T
def islands(ts):
    par={}
    def f(a):
        while par.setdefault(a,a)!=a: par[a]=par[par[a]]; a=par[a]
        return a
    tris=[]
    for name,uv,I in ts:
        k=[tuple(x) for x in np.round(uv*4096).astype(int)]
        for t in I:
            a,b_,c=(k[i] for i in t); par[f(a)]=f(b_); par[f(b_)]=f(c); tris.append((a,uv[t],name))
    ids={}; lab=Image.new('I',(Z,Z),0); d=ImageDraw.Draw(lab); names=defaultdict(set)
    for a,u,name in tris:
        r=ids.setdefault(f(a),len(ids)+1); names[r].add(name); d.polygon([tuple(x) for x in u*Z],fill=r,outline=r)
    return np.asarray(lab),names
