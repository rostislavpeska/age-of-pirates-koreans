"""re-read the shipped gr2s; pose the model with the gxo keys and compare with the source glTF skinning"""
import sys; S=sys.argv[1]; sys.argv=['build.py',S]; sys.path.insert(0,S); import build as b, numpy as np
from gr2_lint import read_raw,check_winding,check_tangents; from gr2_read import Gr2; from gr2_dump import refs
from gr2_fixups import orphan_fixups
def skel(p): g=Gr2(p); return g.crc_check(),g.array(refs(g,g.root()['Skeletons'])[0][0]['Bones'])
def keys(clip):
    K={};c=None
    for l in open(f'{S}/out/{b.NAME}_{clip}.gxo'):
        if l[0]=='c' and l[1]==' ': c=l.split('"')[1]; K[c]=[]
        elif l[0]=='k': K[c].append([float(x) for x in l.split()[1:]])
    return {k:np.array(v) for k,v in K.items()}
def gltf(clip,fi):
    a=next(x for x in b.G['animations'] if x['name']==clip); ch={}
    for c in a['channels']: o=b.num(c['target']['node']); v=b.acc(a['samplers'][c['sampler']]['output']); ch.setdefault(o,{})[c['target']['path']]=v[min(fi,len(v)-1)]
    def w(o):
        R,t=b.local(o,ch.get(o,{})); p=b.par.get(b.node[o])
        if p is not None and b.num(p)<64: PR,pt=w(b.num(p)); return PR@R,pt+PR@t
        return R,t
    return w
for dam in(0,1):
    p=f'{S}/out/{b.NAME}{"_damaged" if dam else ""}.gr2'; crc,B=skel(p); info=read_raw(p); names=[x['Name'] for x in B]
    print(p[-28:],'crc',crc,'orphans',len(orphan_fixups(p)['orphans']),'bones',len(B),'dup names',len(names)-len(set(names)),'meshes',len(info['render']),'tris',sum(len(m['tris']) for m in info['render']))
    r=check_winding('x',info); print('  winding',{k:v for k,v in r.items() if k!='meshes'} if isinstance(r,dict) else r); r=check_tangents('x',info); print('  ',str(r)[:200])
    a=np.concatenate([m['pos'] for m in info['render']]); print('  bbox',a.min(0).round(2),a.max(0).round(2))
    rest=[np.linalg.inv(np.array(x['InverseWorldTransform']).reshape(4,4)).T for x in B]; loc=[]
    for i,x in enumerate(B): q=x['ParentIndex'][0]; loc.append(np.linalg.inv(rest[q])@rest[i] if q>=0 else rest[i]); t=x['Transform']; assert np.allclose(loc[i][:3,3],t[1:4],atol=2e-3),(x['Name'],loc[i][:3,3],t[1:4])
    for n in ('animtrans01','animtrans02','animtrans03','animtrans04','animtrans05'):
        if n in names: print('  ',n,'parent',names[B[names.index(n)]['ParentIndex'][0]],'identity',np.allclose(rest[names.index(n)],np.eye(4),atol=1e-3))
    for clip,fi in(('walk',0),('walk',17),('idle',0),('idle',60)):
        K=keys(clip); W=[]
        for i,x in enumerate(B):
            L=loc[i].copy()
            if x['Name'] in K: k=K[x['Name']][fi]; L=np.eye(4); L[:3,:3]=b.Mm@k[:9].reshape(3,3).T@b.Mm.T; L[:3,3]=b.Mm@k[9:]
            q=x['ParentIndex'][0]; W.append(W[q]@L if q>=0 else L)
        w=gltf(clip,fi); err=0
        for o,n in b.nm.items():
            if 'muzzle' in n: continue
            i=names.index(n); X=np.array([[0,0,0],[1,2,3.]]); R,t=w(o); R0,t0=b.world(o)
            src=b.E((R@(R0.T@(X-t0).T)).T+t); mv=W[i]@np.linalg.inv(rest[i]); got=(mv[:3,:3]@b.E(X).T).T+mv[:3,3]; err=max(err,abs(src-got).max())
        print('  pose',clip,fi,'max error vs source',round(float(err),5))
