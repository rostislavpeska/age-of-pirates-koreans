# Stronger wood + AO for model-55f2. Audit: reuse_search found no registered wood/AO pattern (2026-12-24); scratch, one asset.
from isl import *
import colorsys
from scipy import ndimage as nd
rng=np.random.default_rng(55)
T=pages(); lum=lambda a:a@np.array([.2126,.7152,.0722])
def noise(sx,sy,s):
    n=nd.gaussian_filter(np.random.default_rng(s).standard_normal((Z,Z)),(sy,sx),mode='wrap'); return n/n.std()
# grain along x; transposed for grain along y
wx,wy=noise(150,26,8),noise(60,14,9); yy,xx=np.mgrid[0:Z,0:Z]
G=.45*noise(45,1.0,1)+1.0*noise(130,2.4,2)+.75*noise(190,4.5,3)
G=nd.map_coordinates(G,[yy+5*wx+2*wy,xx],order=1,mode='wrap'); G/=G.std()
C=noise(26,.8,6); C=np.clip(C-2.3,0,1)                       # rare dark cracks
B=noise(120,16,4)
DYN={f'object {i}' for i in list(range(70,82))+[85,86]}
def nails(pl,n,sz,horiz,shape):
    o=np.zeros(shape)
    for j,sl in enumerate(nd.find_objects(pl),1):
        if sl is None or sz[j-1]<2500: continue
        a,b=(sl[1],sl[0]) if horiz else (sl[0],sl[1]); Ln=a.stop-a.start; W=b.stop-b.start
        if W<22 or W>75 or Ln<3*W: continue
        for u in (a.start+11,a.stop-12):
            for v in (b.start+.28*W,b.start+.72*W):
                y,x=(v,u) if horiz else (u,v); y0,x0=int(y),int(x); r=5
                ys=slice(max(y0-r,0),y0+r+1); xs=slice(max(x0-r,0),x0+r+1); Y,X=np.mgrid[ys,xs]
                if ys.stop>shape[0] or xs.stop>shape[1]: continue
                o[ys,xs]=np.maximum(o[ys,xs],np.clip(3.4-np.hypot(Y-y,X-x),0,1))
    return o
def run(kg=.20,kp=.13,kc=.75,kao=.55):
    for k in (0,1):
        lab,names=islands(T[k])
        src=np.asarray(Image.open(R+f'maps/model-55f2-{k}-basecolor.png').convert('RGB')).astype(float)
        nrm=np.asarray(Image.open(R+f'maps/model-55f2-{k}-normals.png').convert('RGB')).astype(float)/127.5-1
        msk=np.asarray(Image.open(R+f'maps/model-55f2-{k}-masks.png').convert('RGB')).astype(float)
        ao=np.asarray(Image.open(f'tex/ao_material_{k+1}.png').convert('RGB'))[...,0]/255.
        L=lum(src); H=np.zeros((Z,Z)); out=src.copy(); wood=np.zeros((Z,Z),bool); dyn=np.zeros((Z,Z),bool); nv=nh=np_=0
        for i,sl in enumerate(nd.find_objects(lab),1):
            if sl is None: continue
            m=lab[sl]==i
            if names[i]&DYN: dyn[sl]|=m
            if m.sum()<30 or names[i]=={'object 66'}: continue
            c=src[sl][m]; med=np.median(c,0); h,s,v=colorsys.rgb_to_hsv(*(med/255))
            if not(.02<h<.087 and .30<s<.62 and .2<v<.56) or np.median(msk[sl][...,2][m])>=40: continue
            mx=c.max(1); mn=c.min(1)
            if ((mx-mn)/(mx+1)>.8).mean()>.12: continue           # painted flower friezes
            l=L[sl]; f=np.where(m,l,np.median(l[m])); gy=np.abs(np.diff(f,axis=0)).mean() if f.shape[0]>1 else 0; gx=np.abs(np.diff(f,axis=1)).mean() if f.shape[1]>1 else 0
            asp=(sl[1].stop-sl[1].start)/(sl[0].stop-sl[0].start); horiz = gy>=gx if max(asp,1/asp)<3 else asp>1
            nh+=horiz; nv+=(not horiz); wood[sl]|=m
            g_=(G if horiz else G.T)[sl]; b_=(B if horiz else B.T)[sl]
            w=nd.gaussian_filter(m.astype(float),9)+1e-6; base=nd.gaussian_filter(np.where(m,l,0),9)/w      # local mean inside the island
            seam=np.clip((base*.72-l)/(base*.35+1e-6),0,1)*m                                                     # dark plank joints
            sl_,sn=nd.label(seam>.12,np.ones((3,3))); ss=nd.sum(seam>.12,sl_,np.arange(1,sn+1)) if sn else []; seam=seam*np.r_[0,(np.asarray(ss)>110)*1.0][sl_]   # joints only, no pits
            pl,n=nd.label((seam<.25)&m); tone=np.zeros(m.shape); np_+=n
            if n:
                sz=nd.sum(m,pl,np.arange(1,n+1)); t=np.where(sz>400,rng.normal(0,1,n).clip(-1.6,1.6),0); tone=np.r_[0,t][pl]
            detail=(l-base)/(base+1e-6)
            c_=(C if horiz else C.T)[sl]; nail=nails(pl,n,sz if n else [],horiz,m.shape)*m; mul=(1+kc*detail+kg*g_*(1-seam)+.07*b_+kp*tone)*(1-.55*c_)*(1-.6*nail); mul=np.clip(mul,.30,1.75)*(1-.45*seam)
            warm=np.stack([1+.035*tone,1+0*tone,1-.05*tone],-1)
            new=base[...,None]*(src[sl]/(l[...,None]+1e-6))*mul[...,None]*warm*np.array([1.10,1.05,.90])*1.13
            out[sl][m]=new[m]
            sd=nd.distance_transform_edt(~((seam>.3)&m)); plank=1-np.exp(-sd/2.6)                         # rounded plank edges, deep joints
            H[sl][m]=(5.2*plank+.62*np.clip(nd.gaussian_filter(g_,.8),-2.5,2.5)+.35*b_-2.2*c_-1.8*nail)[m]
            r=msk[sl][...,1]; r[m]=np.clip(r[m]+14*seam[m]-7*g_[m],120,215)
        # relief: same sign as the source map (measured below), added in slope space
        d=np.stack([-np.gradient(H,axis=1),SG*np.gradient(H,axis=0)],-1)*.34; edge=nd.binary_erosion(wood,iterations=2); d[~edge]=0
        z=np.clip(nrm[...,2],.2,1); s0=nrm[...,:2]/z[...,None]
        sm=lambda q: np.stack([nd.gaussian_filter(s0[...,j],q) for j in (0,1)],-1)
        clean=1.35*sm(2.1)                                                                                   # drops the pixel grit, keeps the motifs
        big=np.where(np.abs(sm(5))>.12,sm(3),0)                                                              # wood keeps only the baked edges
        keep=nrm if False else s0
        roof=np.zeros((Z,Z),bool)
        for i in range(1,lab.max()+1):
            if names[i]=={'object 66'} or (k==0 and i in (117,118)): roof|=lab==i
        xy=np.where(wood[...,None],.6*big+d,np.where(roof[...,None],1.15*sm(.7),clean)); n2=np.dstack([xy,np.ones((Z,Z))]); n2/=np.linalg.norm(n2,axis=-1,keepdims=True)
        n2=np.where((lab>0)[...,None],n2,nrm)
        a=np.clip(ao,.0,1); a=np.where(dyn,np.maximum(a,.72),np.maximum(a,.16)); a=nd.gaussian_filter(a,1.0); a[lab==0]=1
        # bleed AO past island edges
        idx=nd.distance_transform_edt(lab==0,return_distances=False,return_indices=True); near=nd.distance_transform_edt(lab==0)<8; a=np.where((lab==0)&near,a[tuple(idx)],a)
        out=out*(1-kao*(1-a))[...,None]
        msk[...,0]=a*255
        for nme,arr in (('BaseColor',out),('Normals',(n2+1)*127.5),('Masks',msk)): Image.fromarray(np.clip(arr,0,255).round().astype('uint8')).save(f'tex/new{k}_{nme}.png')
        x=lum(src)[wood]; y=lum(out)[wood]; print(k,'wood',wood.mean().round(3),'islands h/v',nh,nv,'planks',np_,'mean',x.mean().round(1),y.mean().round(1),'std',x.std().round(1),y.std().round(1))
SG=1
if __name__=='__main__': run()
