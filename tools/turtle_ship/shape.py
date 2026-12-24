"""model-55f2 -> tex/v2.glb: almond plan (half width x w(z)), thinner taller masts, flag bones below the tips, flags swapped.
Owner 24 Dec 2026. Audit: gr2_editmesh/ship-sails tools edit GR2 meshes, none warps a skinned GLB with its rest pose and clips."""
from glb import *
import copy,sys
ZC=-1.
def w(z): u=(z-ZC); u=np.where(u>0,u/18.5,-u/20.); return np.where(z>ZC,1.07-.47*np.abs(u)**2.1,1.07-.36*np.abs(u)**2.1)
def dw(z): return (w(z+1e-3)-w(z-1e-3))/2e-3
def warp(P,N=None):
    a=w(P[:,2]); Q=P.copy(); Q[:,0]*=a
    if N is None: return Q
    M=N.copy(); M[:,0]=N[:,0]/a; M[:,2]=N[:,2]-dw(P[:,2])*P[:,0]/a*N[:,0]; return Q,M/np.linalg.norm(M,axis=1,keepdims=True)
# sails, owner 24 Dec 2026: turned "very very little", a little different on each mast (port end towards the bow; 28 degrees was "too much"),
# and closing by the cloth shrinking in height while the bars keep their size (vanilla Fuchuan), but "on the bottom of the mast as it was",
# not up at the top yard as the Fuchuan does. LOW: height of the bottom bar when closed.
SAILYAW,FURL,LOW={40:-8.,59:-12.},.25,9.02; SAILS={o:(r,az) for r,ids,az in((40,[*range(25,41)],5.36),(59,[*range(41,60)],-4.63)) for o in ids}; CLOTH={*range(30,40),*range(47,59)}
MAST=((5.36,18.2,21.6),(-4.63,20.5,24.6))      # axis z, old tip, new tip
def masts(P,ob):
    P=P.copy()
    for az,top,new in MAST:
        r=np.hypot(P[:,0],P[:,2]-az); near=(r<.75)&(P[:,1]>9.05)
        f=np.interp(P[:,1],[9.05,13.5,top],[.92,.80,.62]); 
        tip=near&(P[:,1]>top-.35)&(ob==69)&(r<.3); f=np.where(tip,.42,f)
        P[near,0]*=f[near]; P[near,2]=az+(P[near,2]-az)*f[near]; P[tip,1]+=new-top
    return P
def split(A,F,lim=2.3):
    """conforming midpoint split of every edge longer than lim along the hull"""
    for _ in range(4):
        P=A['POSITION']; E=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); L=np.abs(P[E[:,0],2]-P[E[:,1],2])>lim; ed=np.unique(E[L],axis=0)
        if not len(ed): break
        n=len(P); ix={tuple(e):n+i for i,e in enumerate(ed)}
        for k,v in A.items():
            m=v[ed[:,0]] if k in('JOINTS_0','WEIGHTS_0') else (v[ed[:,0]]+v[ed[:,1]])/2
            if k=='NORMAL': m=m/np.maximum(np.linalg.norm(m,axis=1,keepdims=True),1e-9)
            A[k]=np.concatenate([v,m.astype(v.dtype)])
        o=[]
        for a,b_,c in F.tolist():
            q=[ix.get((min(x,y),max(x,y))) for x,y in((a,b_),(b_,c),(c,a))]; k=sum(x is not None for x in q)
            if k==0: o.append((a,b_,c)); continue
            v=[a,b_,c]
            while not(q[0] is not None and (k!=2 or q[1] is not None)): v=v[1:]+v[:1]; q=q[1:]+q[:1]
            a,b_,c=v; x,y,z=q
            if k==1: o+=[(a,x,c),(x,b_,c)]
            elif k==2: o+=[(x,b_,y),(a,x,y),(a,y,c)]
            else: o+=[(a,x,z),(x,b_,y),(z,y,c),(x,y,z)]
        F=np.array(o)
    return A,F
def oar(P):
    """shaft x1.9, blade x1.3 wide and x1.9 thick, about the oar's own axis; length unchanged"""
    c=P.mean(0); ax=np.linalg.svd(P-c,full_matrices=False)[2][0]; ax=ax*(1 if ax[1]<0 else -1); ends=(P-c)@ax; sh=P[ends<1.]; h=[sh[(ends[ends<1.]<ends.min()+.05)].mean(0),sh[(ends[ends<1.]>-3)].mean(0)]; ax=(h[1]-h[0])/np.linalg.norm(h[1]-h[0]); c=h[0]
    t=(P-c)@ax; r=(P-c)-t[:,None]*ax; t0=t.max()-3.4; fz=np.interp(t,[t.max()-1.9,t.max()-1.2],[1.9,1.3]); up=np.cross(ax,[0,0,1.]); return c+t[:,None]*ax+(r@up*1.9)[:,None]*up+np.array([0,0,1.])*(r[:,2]*fz)[:,None]
def port(P,zs):
    P=P.copy(); z=zs[np.abs(P[:,2:3]-zs[None]).argmin(1)]; P[:,2]=z+(P[:,2]-z)*1.35; P[:,1]=3.4+(P[:,1]-3.4)*1.35; return P
num=lambda i:int(g['nodes'][i]['name'].split()[1])
def Ry(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
if __name__=='__main__':
    G=copy.deepcopy(g); out=bytearray(B)
    def put(a,comp,typ,mm=False):
        while len(out)%4: out.append(0)
        a=np.asarray(a); G['bufferViews'].append(dict(buffer=0,byteOffset=len(out),byteLength=a.nbytes)); out.extend(a.tobytes()); d=dict(bufferView=len(G['bufferViews'])-1,componentType=comp,count=len(a),type=typ)
        if mm: d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        G['accessors'].append(d); return len(G['accessors'])-1
    nd={num(i):i for i in range(len(g['nodes']))}; RT={}
    for o in range(1,25):
        n=G['nodes'][nd[o]]; t=np.array(n.get('translation',[0,0,0]),float); t2=t.copy(); t2[0]*=w(t[2]); yaw=np.eye(3)
        if o<=12: yaw=Ry(np.arctan(dw(t[2])*t[0]) if t[0]>0 else np.arctan(dw(t[2])*t[0]))
        RT[o]=(yaw,t,t2); n['translation']=t2.tolist()
        if o<=12:
            from scipy.spatial.transform import Rotation as Ro; n['rotation']=[float(v) for v in (Ro.from_matrix(yaw)*Ro.from_quat(n.get('rotation',[0,0,0,1]))).as_quat()]
    for a in G['animations']:
        for c in a['channels']:
            o=num(c['target']['node'])
            if o in RT and c['target']['path']=='translation': s=a['samplers'][c['sampler']]; v=acc(s['output']).copy(); v+= (RT[o][2]-RT[o][1]).astype(np.float32); s['output']=put(v.astype(np.float32),5126,'VEC3')
            if o in RT and o<=12 and c['target']['path']=='rotation':
                from scipy.spatial.transform import Rotation as Ro
                s=a['samplers'][c['sampler']]; v=acc(s['output']); assert s.get('interpolation','LINEAR')!='CUBICSPLINE'; s['output']=put((Ro.from_matrix(RT[o][0])*Ro.from_quat(v)).as_quat().astype(np.float32),5126,'VEC4')
    SY={r:Ry(np.radians(a)) for r,a in SAILYAW.items()}; REST={o:np.array(g['nodes'][nd[o]].get('translation',[0,0,0]),float) for o in SAILS}; SW={}
    for o,(r,az) in SAILS.items():
        c=np.array([0,0,az]); q=SY[r]@(REST[o]-c)+c if o==r else SY[r]@REST[o]; G['nodes'][nd[o]]['translation']=q.tolist(); SW[o]=q
    for a in G['animations']:
        a['channels']=[c for c in a['channels'] if num(c['target']['node']) not in SAILS]; T=next(a['samplers'][c['sampler']]['input'] for c in a['channels']); ti=put(np.array([[acc(T).min()],[acc(T).max()]],np.float32),5126,'SCALAR',True)
        for o,(r,az) in SAILS.items():
            t=SW[o].copy(); sc_=np.ones(3)
            if a['name']=='idle':
                if o==r: t[1]=LOW
                else: t[1]*=FURL
                if o in CLOTH: sc_[1]=FURL
            for path,v in(('translation',t),('rotation',[0,0,0,1]),('scale',sc_)):
                a['samplers'].append(dict(input=ti,output=put(np.array([v,v],np.float32),5126,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers'])-1,target=dict(node=nd[o],path=path)))
    OARS={}
    for n in G['nodes']:
        if 'mesh' in n and 70<=num(G['nodes'].index(n))<=81:
            A=np.concatenate([acc(p['attributes']['POSITION']) for p in g['meshes'][n['mesh']]['primitives']]).astype(float); Q=oar(A); k={tuple(a):q for a,q in zip(A,Q)}; OARS[num(G['nodes'].index(n))]=lambda P,k=k: np.array([k[tuple(p)] for p in P])
    tri0=tri1=0
    for n in G['nodes']:
        if 'mesh' not in n: continue
        ob=num(G['nodes'].index(n)); J=[num(j) for j in G['skins'][n['skin']]['joints']]
        for p in G['meshes'][n['mesh']]['primitives']:
            A={k:acc(v).copy() for k,v in p['attributes'].items() if k in('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')}; F=acc(p['indices']).reshape(-1,3).astype(int); tri0+=len(F)
            if ob in(67,68,83): A,F=split(A,F)
            tri1+=len(F); P=A['POSITION'].astype(float); N=A['NORMAL'].astype(float); j=np.array(J)[A['JOINTS_0'][np.arange(len(P)),A['WEIGHTS_0'].argmax(1)]]; st=j==64
            if 70<=ob<=81: P=OARS[ob](P)
            if ob==82: P=port(P,np.array(sorted({float(RT[o][1][2]) for o in range(13,25)})))
            if ob!=66 and st.any(): Q,M=warp(P[st],N[st]); P[st]=masts(Q,ob); N[st]=M
            for o in set(j)&set(SAILS): s=j==o; c=np.array([0,0,SAILS[o][1]]); Y=SY[SAILS[o][0]].T; P[s]=(P[s]-c)@Y+c; N[s]=N[s]@Y
            for o in set(j)&set(RT): yaw,t,t2=RT[o]; s=j==o; P[s]=(P[s]-t)@yaw.T+t2; N[s]=N[s]@yaw.T
            ct={'JOINTS_0':p['attributes']['JOINTS_0'],'WEIGHTS_0':p['attributes']['WEIGHTS_0']}
            p['attributes']={'POSITION':put(P.astype(np.float32),5126,'VEC3',True),'NORMAL':put(N.astype(np.float32),5126,'VEC3'),'TEXCOORD_0':put(A['TEXCOORD_0'].astype(np.float32),5126,'VEC2'),**{k:put(A[k],g['accessors'][v]['componentType'],'VEC4') for k,v in ct.items()}}
            p['indices']=put(F.reshape(-1,1).astype(np.uint32),5125,'SCALAR')
    FL={60:[0,MAST[0][2]-2.3,MAST[0][0]],61:[0,MAST[1][2]-2.3,MAST[1][0]]}
    for s in G['skins']:
        m=acc(s['inverseBindMatrices']).copy()
        for i,j in enumerate(s['joints']):
            o=num(j)
            if o in SAILS: x=np.eye(4); r,az=SAILS[o]; x[:3,3]=-(SW[o] if o==r else SW[o]+SW[r]); m[i]=x.T.reshape(-1)
            if o in FL: x=np.eye(4); x[:3,3]=np.array(g['nodes'][nd[o]]['translation'],float)-FL[o]; m[i]=(m[i].reshape(4,4).T@x).T.reshape(-1)
            if o in RT: x=np.eye(4); x[:3,:3]=RT[o][0].T; x[:3,3]=RT[o][1]-RT[o][0].T@RT[o][2]; m[i]=(m[i].reshape(4,4).T@x).T.reshape(-1)
        s['inverseBindMatrices']=put(m.astype(np.float32),5126,'MAT4')
    G['nodes'][nd[60]]['translation']=[0,MAST[0][2]-2.3,MAST[0][0]]      # garrison flag: smaller front mast
    G['nodes'][nd[61]]['translation']=[0,MAST[1][2]-2.3,MAST[1][0]]      # civ flag: taller rear mast, 1.27 game units below the tip as on the Ironclad
    G['buffers'][0]['byteLength']=len(out); js=json.dumps(G,separators=(',',':')).encode(); js+=b' '*(-len(js)%4)
    while len(out)%4: out.append(0)
    open('tex/v2.glb','wb').write(struct.pack('<4sII',b'glTF',2,28+len(js)+len(out))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(out),b'BIN\0')+out)
    json.dump({o:RT[o][0].tolist() for o in range(1,13)},open('tex/yaw.json','w')); r64=G['nodes'][nd[64]]; assert not any(k in r64 for k in('translation','rotation','scale','matrix')) or r64.get('translation',[0,0,0])==[0,0,0],r64
    print('tris',tri0,'->',tri1,'width factor bow/mid/stern',w(np.array([17.5,14.6,-1,-14.3,-21.])).round(2),'cannon yaw deg',[round(float(np.degrees(np.arctan2(RT[o][0][0,2],RT[o][0][0,0]))),1) for o in range(1,7)])
