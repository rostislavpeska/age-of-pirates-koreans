"""Turtle ship (blendif.ai model-55f2) -> AoE3DE unit on the Ironclad skeleton. Scratch, one asset; reuses the mod's writers.
Audit: ship-sails / gr2_addbones / multimaterial_gr2 / converter reused; new = glTF rigid parts -> parts, chunk assignment, clip -> GXO."""
import sys,os,subprocess,struct,zlib,json
M=os.getcwd(); S=sys.argv[1]; sys.path[:0]=['scripts/havok',S]; os.makedirs(S+'/out',exist_ok=True)
import numpy as np
from scipy.spatial import cKDTree
from gr2_read import Gr2; from gr2_dump import refs
from gr2_lint import read_raw
from glb import g as G,acc
import multimaterial_gr2 as MM
KS=.93; SC,DY=.55*KS,-1.4*KS; NAME='korean_turtle_ship'
D=np.diag([-1.,1,1]); num=lambda i:int(G['nodes'][i]['name'].split()[1])
E=lambda p:(np.asarray(p,float)*SC)*[-1,1,1]+[0,DY,0]
node={num(i):i for i in range(len(G['nodes']))}; par={c:i for i,n in enumerate(G['nodes']) for c in n.get('children',[])}
def qR(q): x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def local(o,ch={}): n=G['nodes'][node[o]]; return qR(ch.get('rotation',n.get('rotation',[0,0,0,1])))@np.diag(ch.get('scale',[1,1,1])),np.array(ch.get('translation',n.get('translation',[0,0,0])),float)
def world(o):
    R,t=local(o); p=par.get(node[o])
    if p is not None and num(p)<64: PR,pt=world(num(p)); return PR@R,pt+PR@t
    return R,t
# ---------- bone names (glTF +x side = engine -x = Ironclad "l" side)
nm={}
for i in range(6): nm[1+i]=f'bone_muzzlel0{i+1}'; nm[7+i]=f'bone_muzzler0{i+1}'; nm[13+i]=f'bone_oarl0{i+1}'; nm[19+i]=f'bone_oarr0{i+1}'
nm[40]='bone_sail_front'; nm.update({25+i:f'bone_sail_front_{i+1:02d}' for i in range(15)}); nm[59]='bone_sail_rear'; nm.update({41+i:f'bone_sail_rear_{i+1:02d}' for i in range(18)})
OAR=list(range(13,25)); SF=[40]+list(range(25,40)); SR=[59]+list(range(41,59))
# the clips scale the sail cloth in height (shape.py): a pure vertical scale on a bone at rest without rotation, the mesh on its child bone
# (AoP skill ship-sails)
CLOTH=list(range(30,40))+list(range(47,59)); mb=lambda o:nm[o]+'_cloth' if o in CLOTH else nm[o]
wE={o:(D@world(o)[0]@D,E(world(o)[1])) for o in nm}
Mm=np.array([[-1,0,0],[0,0,1],[0,-1,0]],float)     # gxo -> engine
def bline(name,p,R,t): Rg=Mm.T@R@Mm; tg=Mm.T@t; return f'b "{name}" {p} '+' '.join(f'{v:.9g}' for v in [*Rg.T.reshape(-1),*tg])
YAW={int(k):D@np.array(v)@D for k,v in json.load(open(S+'/tex/yaw.json')).items()} if os.path.exists(S+'/tex/yaw.json') else {}
OUT=lambda s,o=0:YAW.get(o,np.eye(3))@np.array([[0,s,0],[-s,0,0],[0,0,1.]])   # column axes: +Y points outward (Ironclad damaged muzzles), s=+1 for +x
def table(damaged):
    rows=[('ROOT',0,np.eye(3),np.zeros(3))]; idx={}
    def add(n,p,R,t): rows.append((n,p,R,t)); idx[n]=len(rows)
    for s,l in ((-1,'l'),(1,'r')): add(f'bone_muzzle{l}06',1,OUT(s,(1 if l=='l' else 7)+5),wE[(1 if l=='l' else 7)+5][1])
    at={'f':1,'r':1,'a':1,'b':1,'c':1}
    if damaged:
        # animtrans01 (flagpole piece) carries the front sail, animtrans02 (rear pole piece) the rear one; oars follow their hull third
        for k,(a,piece) in {'f':('animtrans01','flagpole_metal_solid_0'),'r':('animtrans02','roof_metal_solid_03_0')}.items(): rows.append((a,1,np.eye(3),np.zeros(3))); at[k]=len(rows)
        for k,(a,piece) in {'a':('animtrans03','hulla_wood_solid_03'),'b':('animtrans04','hullb_wood_solid_02'),'c':('animtrans05','hullc_wood_solid_01')}.items():
            rows.append((piece,1,np.eye(3),np.zeros(3))); rows.append((a,len(rows),np.eye(3),np.zeros(3))); at[k]=len(rows)
    for o in OAR: z=wE[o][1][2]/KS; add(nm[o],at['a' if z>2.2 else 'b' if z>-2 else 'c'],*wE[o])
    for grp,k in ((SF,'f'),(SR,'r')):
        add(nm[grp[0]],at[k],*wE[grp[0]])
        for o in grp[1:]: add(nm[o],idx[nm[grp[0]]],*wE[o])
        for o in grp[1:]:
            if o in CLOTH: add(mb(o),idx[nm[o]],*wE[o])
    p=f'{S}/out/bones_{int(damaged)}.gxo'; open(p,'w').write('\n'.join(bline(*r) for r in rows)+'\n'); return p
MOVE={**{f'bone_muzzlel0{i}':(OUT(-1,i),wE[i][1]) for i in range(1,6)},**{f'bone_muzzler0{i}':(OUT(1,6+i),wE[6+i][1]) for i in range(1,6)},
 'bone_flag_civ':(None,E(world(61)[1])),'bone_garrisonflag':(None,E(world(60)[1])),'bone_hitpointbar':(None,E(world(63)[1])),
 'bone_front_wake':(None,np.array([0,0,10.2])*KS),'bone_front_foam':(None,np.array([0,0,11.4])*KS),'bone_smoke_01':(None,E([0,7.2,20.6])),'bone_smoke_02':(None,E([0,7.2,20.6]))}
def qof(R):
    from scipy.spatial.transform import Rotation as Ro; return Ro.from_matrix(R).as_quat()
def move(path):
    g=Gr2(path); d=bytearray(g.data); sk=refs(g,g.root()['Skeletons'])[0][0]; _,n,bp,ref=sk['Bones']; B=g.array(sk['Bones']); base=g.sections[bp[0]]['data_off']+bp[1]
    W=[np.linalg.inv(np.array(b['InverseWorldTransform']).reshape(4,4)).T for b in B]; done=set()
    for i,b in enumerate(B):
        if b['Name'] not in MOVE: continue
        R,t=MOVE[b['Name']]; R=W[i][:3,:3] if R is None else R; P=W[b['ParentIndex'][0]]; w=np.eye(4); w[:3,:3]=R; w[:3,3]=t; l=np.linalg.inv(P)@w
        struct.pack_into('<I3f4f9f',d,base+164*i+12,3,*l[:3,3],*qof(l[:3,:3]),1,0,0,0,1,0,0,0,1); struct.pack_into('<16f',d,base+164*i+80,*np.linalg.inv(w).T.reshape(-1)); done.add(b['Name'])
    struct.pack_into('<I',d,40,zlib.crc32(bytes(d[g.sec_table:]))&0xffffffff); open(path,'wb').write(d); assert Gr2(path).crc_check(); print('moved',len(done),'missing',set(MOVE)-done)
def sh(*a): r=subprocess.run([sys.executable,*a],capture_output=True,text=True); assert r.returncode==0,r.stdout[-1500:]+r.stderr[-1500:]; return r.stdout
def donor(src,dam):
    a,b=f'{S}/out/d{int(dam)}_a.gr2',f'{S}/out/d{int(dam)}_b.gr2'
    sh('scripts/havok/gr2_rename.py',src,a,'bone','bone_muzzler05_ncl1_1','bone_muzzlel05'); 
    print(sh('scripts/havok/gr2_addbones.py',a,table(dam),b,'--inplace','--map','mirror').splitlines()[-1][:200]); move(b); return b
# ---------- geometry
def prims():
    for n in G['nodes']:
        if 'mesh' not in n: continue
        sk=[num(j) for j in G['skins'][n['skin']]['joints']]
        for p in G['meshes'][n['mesh']]['primitives']:
            A=p['attributes']; J=acc(A['JOINTS_0']); w=acc(A['WEIGHTS_0']); j=J[np.arange(len(J)),w.argmax(1)]
            uv=acc(A['TEXCOORD_0']).astype(float); uv[:,1]=1-uv[:,1]
            yield int(n['name'].split()[1]),'mat'+'ab'[p['material']],E(acc(A['POSITION'])),acc(A['NORMAL']).astype(float)*[-1,1,1],uv,np.array([sk[k] for k in j]),acc(p['indices']).reshape(-1,3)[:,[0,2,1]]
def comps(P,F):
    k=np.unique(np.round(P,4),axis=0,return_inverse=True)[1].reshape(-1); par=np.arange(k.max()+1)
    def f(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for t in k[F]: a=f(t[0]); par[f(t[1])]=a; par[f(t[2])]=a
    return np.array([f(x) for x in k[F[:,0]]])
ORIG=MM.retangent; FADE={False:127,True:64}
def fade(t,f): t=t.copy(); t[:,3]=(t[:,3].astype(np.int64)&128|f).astype(np.uint8).view(np.int8); return t
def build(dam):
    don=donor(f'{S}/van/iron/ironclad{"_damaged" if dam else ""}.gr2',dam); parts=[]; used={}
    if dam:
        V=[(m['pos'][m['bone']==k],b) for m in read_raw(don)['render'] for k,b in enumerate(m['bone_names']) if '_solid_' in b and not b.startswith(('lid','flagpole','cannon','chunkb'))and b!='roof_metal_solid_03_0']
        pts=np.concatenate([p for p,_ in V]); own=np.concatenate([[b]*len(p) for p,b in V]); tree=cKDTree(pts)
        cz={b:p.mean(0) for m in read_raw(don)['render'] for k,b in enumerate(m['bone_names']) if b.startswith('cannon') for p in [m['pos'][m['bone']==k]]}
        # the turtle is boxier than the Ironclad: compare in each ship's own box
        lo,hi=pts.min(0),pts.max(0); lo2,hi2=np.array([-3.35,-1.4,-11.5])*KS,np.array([3.35,3.7,11.5])*KS; hi[1]=3.2; norm=lambda q:(np.clip(q,lo2,hi2)-lo2)/(hi2-lo2)*(hi-lo)+lo
    for ob,mat,P,N,uv,J,F in prims():
        bone=np.array([mb(o) if o in nm else ('ironclad_main' if not dam else '') for o in J],dtype=object)
        if dam:
            st=J==64; fs=st[F[:,0]]
            if fs.any():
                c=P[F].mean(1); lab=comps(P,F); fb=np.empty(len(F),object)
                for l in np.unique(lab[fs]):
                    s=lab==l; ctr=c[s].mean(0); ext=np.ptp(P[F[s]].reshape(-1,3),axis=0)
                    if ob==66: b='walla_metal_solid_09'                                      # dragon head: one piece with the bow wall
                    elif ob==69 or (ob==84): b='flagpole_metal_solid_0' if ctr[2]>.8*KS else 'roof_metal_solid_03_0'   # masts and ropes with their sail
                    elif ext.max()<2.6*KS: b=None; q=own[tree.query(norm(ctr[None]))[1][0]]; fb[s]=q; continue
                    else: fb[s]=own[tree.query(norm(c[s]),k=1)[1]]; continue
                    fb[s]=b
                # one bone per vertex: duplicate per piece
                for b in sorted(set(fb[fs]),key=str):
                    f=F[fs&(fb==b)]; u,inv=np.unique(f,return_inverse=True); f=inv.reshape(-1,3); vs=[dict(p=P[i],n=N[i],uv=uv[i]) for i in u]
                    fc=f.tolist()
                    if ob in(67,68,83):                                                     # hull and roof shells get an inside face, so broken pieces are not hollow
                        k=len(vs); vs=vs+[dict(p=P[i]-N[i]*.05,n=-N[i],uv=uv[i]) for i in u]; fc=fc+(f[:,[0,2,1]]+k).tolist()
                    parts.append(dict(material=mat,bone=b,vertices=vs,faces=fc)); used[b]=used.get(b,0)+len(fc)
                continue
        for b in sorted(set(bone[F[:,0]]),key=str):
            f=F[bone[F[:,0]]==b]; u,inv=np.unique(f,return_inverse=True); parts.append(dict(material=mat,bone=b,vertices=[dict(p=P[i],n=N[i],uv=uv[i]) for i in u],faces=inv.reshape(-1,3).tolist()))
    out=f'{S}/out/{NAME}{"_damaged" if dam else ""}.gr2'
    if os.path.exists(out): os.remove(out)
    MM.retangent=lambda *a,_f=FADE[dam]: fade(ORIG(*a),_f)      # vanilla fade byte: 127 intact, 64 damaged
    rep=MM.replace(don,parts,out,{k:dict(runtime_name=k,resource_class='own') for k in('mata','matb')},damaged=dam)
    for m in rep['meshes']: print(m['material'],m['vertices'],m['triangles'],len(m['bones']))
    if dam: print({k:v for k,v in sorted(used.items(),key=lambda x:-x[1])})
def anim(clip,out):
    a=next(x for x in G['animations'] if x['name']==clip); K={}; T=None
    for c in a['channels']:
        o=num(c['target']['node'])
        if o in OAR+SF+SR: s=a['samplers'][c['sampler']]; K.setdefault(o,{})[c['target']['path']]=acc(s['output']); t=acc(s['input']).reshape(-1); T=t if T is None or len(t)>len(T) else T
    n=len(T); fps=round((n-1)/float(T[-1]-T[0]),3); L=[f'a {n} {fps:g}','cg "bone_main"']
    for o in OAR+SF+SR:
        root=num(par[node[o]])>=64; L.append(f'c "{nm[o]}"')
        for f in range(n):
            R,t=local(o,{k:v[min(f,len(v)-1)] for k,v in K.get(o,{}).items()}); R=D@R@D; t=E(t) if root else t*SC*[-1,1,1]
            L.append('k '+' '.join(f'{v:.9g}' for v in [*(Mm.T@R@Mm).T.reshape(-1),*(Mm.T@t)]))
    open(out,'w',newline='\n').write('\n'.join(L)+'\n'); print(clip,n,fps,len(K))
if __name__=='__main__':
    build(False); build(True) if 1 else None; anim('idle',f'{S}/out/{NAME}_idle.gxo'); anim('walk',f'{S}/out/{NAME}_walk.gxo')
    print(sh('scripts/havok/converter.py','--format','gr2',f'{S}/out/{NAME}_idle.gxo',f'{S}/out/{NAME}_walk.gxo'))
