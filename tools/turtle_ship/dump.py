# shipped gr2 + ddt -> npz/png for a render of the exact game files
import sys,os; S=sys.argv[1]; sys.argv=['b',S]; sys.path[:0]=[S,'scripts/tools']; import build as b,numpy as np; from gr2_lint import read_raw; import verify_lib as V
A='../age-of-pirates-koreans/art/units/korean_turtle_ship/korean_turtle_ship'
import ddt_read as R
from PIL import Image
for m in 'AB':
    for k in ('BaseColor','Normals')+(('Details',) if m=='B' else ()):
        d=open(f'../age-of-pirates-koreans/art/units/korean_turtle_ship/textures/korean_turtle_ship_mat{m}_{k}.ddt','rb').read(); import struct; o,n=struct.unpack('<II',d[16:24]); im=R.decode_dxt1(d[o:o+n],2048,2048); im=im if isinstance(im,Image.Image) else Image.fromarray(np.asarray(im).astype('uint8')[...,:3]); im.save(f'{S}/tex/g_{m}_{k}.png')
def pose(p,clip,fi,ex=0):
    crc,B=V.skel(p); info=read_raw(p); names=[x['Name'] for x in B]; rest=[np.linalg.inv(np.array(x['InverseWorldTransform']).reshape(4,4)).T for x in B]; K=V.keys(clip,S,b.NAME); W=[]
    for i,x in enumerate(B):
        q=x['ParentIndex'][0]; L=np.linalg.inv(rest[q])@rest[i] if q>=0 else rest[i]
        if x['Name'] in K: k=K[x['Name']][fi]; L=np.eye(4); L[:3,:3]=b.Mm@k[:9].reshape(3,3).T@b.Mm.T; L[:3,3]=b.Mm@k[9:]
        W.append(W[q]@L if q>=0 else L)
    # explode: move every solid piece outward from the ship centre; children follow
    off={}
    if ex:
        ctr={}
        for m in info['render']:
            for j,n in enumerate(m['bone_names']): ctr.setdefault(n,[]).append(m['pos'][m['bone']==j])
        for n,v in ctr.items():
            if '_solid_' in n: c=np.concatenate(v).mean(0); off[n]=(c-[0,1,0])*np.array([1.1,1.3,.55])*ex
    def offs(i):
        while i>=0:
            if names[i] in off: return off[names[i]]
            i=B[i]['ParentIndex'][0]
        return np.zeros(3)
    out=[]
    for m in info['render']:
        P=m['pos'].copy()
        for j,n in enumerate(m['bone_names']):
            i=names.index(n); M=W[i]@np.linalg.inv(rest[i]); s=m['bone']==j if len(m['bone_names'])>1 else slice(None); P[s]=P[s]@M[:3,:3].T+M[:3,3]+offs(i)
        out.append((m['mats'][0],P,m['uv'],m['tris']))
    return out
import pickle; pickle.dump({'walk':pose(A+'.gr2','walk',20),'idle':pose(A+'.gr2','idle',40),'broken':pose(A+'_damaged.gr2','walk',20,.55),'iron':[(m['mats'][0],m['pos'],m['uv'],m['tris']) for m in read_raw(S+'/van/iron/ironclad.gr2')['render']]},open(S+'/out/pose.pkl','wb'))
