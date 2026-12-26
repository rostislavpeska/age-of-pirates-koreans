import os,sys
if len(sys.argv)>1: os.environ['TURTLE_GLB']=sys.argv[1]
from glb import *; from scipy.spatial.transform import Rotation as Ro
par={c:i for i,n in enumerate(g['nodes']) for c in n.get('children',[])}
def W(i):
    n=g['nodes'][i]; m=np.eye(4); m[:3,:3]=Ro.from_quat(n.get('rotation',[0,0,0,1])).as_matrix()*np.array(n.get('scale',[1,1,1])); m[:3,3]=n.get('translation',[0,0,0]); return W(par[i])@m if i in par else m
bad={}
for s in g['skins']:
    I=acc(s['inverseBindMatrices'])
    for k,j in enumerate(s['joints']):
        e=float(abs(W(j)@I[k].reshape(4,4).T-np.eye(4)).max())
        if e>1e-3: bad[g['nodes'][j]['name']]=round(e,3)
print('bind errors',bad)
