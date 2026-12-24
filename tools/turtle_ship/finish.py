"""After wood.py: sails, gilding, worn edges and iron paint, player colour. Writes tex/fin{0,1}_{BaseColor,Normals,Masks,Details}.png
Owner 24 Dec 2026. Audit: details_full_strength / lighten_under_mask reused as checks; no registered edge-wear or gilding pattern found."""
from isl import *
from scipy import ndimage as nd
from skimage.color import rgb2hsv
import colorsys
ga=nd.gaussian_filter
def noise(sx,sy,s): n=ga(np.random.default_rng(s).standard_normal((Z,Z)),(sy,sx),mode='wrap'); return n/n.std()
lum=lambda a:a@np.array([.2126,.7152,.0722]); img=lambda p:np.asarray(Image.open(p).convert('RGB')).astype(float)
N1,N2,N3,N4=noise(9,9,1),noise(2.2,2.2,2),noise(45,45,3),noise(1,1,4); FX,FY=noise(60,2.,5),noise(2.,60,6)
T=pages()
def ramp(g,ks,cs): cs=np.array(cs,float); return np.stack([np.interp(g,ks,cs[:,i]) for i in range(3)],-1)
def sharp(k):
    """UV lines of convex edges sharper than 35 degrees, and texels per model unit"""
    line=Image.new('L',(Z,Z),0); dr=ImageDraw.Draw(line); den=Image.new('F',(Z,Z),0); dd=ImageDraw.Draw(den)
    for n in g['nodes']:
        if 'mesh' not in n: continue
        Ps,Fs,UV,mat=[],[],[],[]; o=0
        for p in g['meshes'][n['mesh']]['primitives']:
            P=acc(p['attributes']['POSITION']); f=acc(p['indices']).reshape(-1,3).astype(int); Ps.append(P); UV.append(acc(p['attributes']['TEXCOORD_0'])*Z); Fs.append(f+o); mat+=[p['material']]*len(f); o+=len(P)
        P=np.concatenate(Ps); F=np.concatenate(Fs); U=np.concatenate(UV); w=np.unique(np.round(P,3),axis=0,return_inverse=True)[1].reshape(-1)
        a,b_,c=P[F[:,0]],P[F[:,1]],P[F[:,2]]; n_=np.cross(b_-a,c-a); ar=np.linalg.norm(n_,axis=1); n_=n_/np.maximum(ar,1e-12)[:,None]; ce=(a+b_+c)/3
        e1,e2=U[F[:,1]]-U[F[:,0]],U[F[:,2]]-U[F[:,0]]; ua=np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]); ed=defaultdict(list)
        for i,t in enumerate(F):
            if mat[i]==k and ar[i]>1e-9: dd.polygon([tuple(x) for x in U[t]],fill=float(np.sqrt(ua[i]/ar[i])))
            for x,y in((0,1),(1,2),(2,0)): ed[tuple(sorted((w[t[x]],w[t[y]])))].append((i,t[x],t[y]))
        for e,l in ed.items():
            if len(l)<2: continue
            for i,x,y in l:
                if mat[i]!=k: continue
                if any(j!=i and n_[i]@n_[j]<.60 and (ce[j]-P[x])@n_[i]<-1e-4 for j,_,_ in l): dr.line([tuple(U[x]),tuple(U[y])],fill=255,width=2)
    return np.asarray(line)>0,np.asarray(den)
def run():
    for k in (0,1):
        lab,names=islands(T[k]); src=img(R+f'maps/model-55f2-{k}-basecolor.png'); m0=img(R+f'maps/model-55f2-{k}-masks.png')
        out=img(f'tex/new{k}_BaseColor.png'); msk=img(f'tex/new{k}_Masks.png'); nr=img(f'tex/new{k}_Normals.png')/127.5-1
        ao=msk[...,0]/255; shade=(1-.55*(1-ao))[...,None]; L=lum(src); hsv=rgb2hsv(src/255); h,s,v=hsv[...,0],hsv[...,1],hsv[...,2]
        det=np.zeros((Z,Z)); H=np.zeros((Z,Z)); line,den=sharp(k); D=nd.distance_transform_edt(~line)
        gold=np.zeros((Z,Z),bool); drag=np.zeros((Z,Z),bool); cloth=np.zeros((Z,Z),bool); wood=np.zeros((Z,Z),bool); red=np.zeros((Z,Z),bool); iron=np.zeros((Z,Z),bool); bronze=np.zeros((Z,Z),bool); painted=np.zeros((Z,Z),bool); roof=np.zeros((Z,Z),bool); pan=np.zeros((Z,Z),bool)
        DEN=np.zeros((Z,Z)); NAR=np.full((Z,Z),99.); cnt=defaultdict(int)
        for i,sl in enumerate(nd.find_objects(lab),1):
            if sl is None: continue
            m=lab[sl]==i; nm_={n[7:] for n in names[i]}; q=den[sl][m]; q=q[q>0]; DEN[sl][m]=np.median(q) if len(q) else 40; NAR[sl][m]=min(m.shape)
            c=np.median(src[sl][m],0); hh,ss,vv=colorsys.rgb_to_hsv(*(c/255)); met=np.median(m0[sl][...,2][m]); rg=np.median(m0[sl][...,1][m])
            def put(a,n): a[sl]|=m; cnt[n]+=1
            if nm_=={'66'}: put(drag,'dragon')
            elif nm_=={'83'} and hh>.4: put(roof,'roof')
            elif nm_<={'85','86'} and rg>225: 
                put(cloth,'cloth'); hz=m.shape[1]>=m.shape[0]; A,W=(m.shape[1],m.shape[0]) if hz else (m.shape[0],m.shape[1]); u,t=np.meshgrid(np.arange(A),np.arange(W)); full=A>300
                n1,n2,n3,n4=[(q[sl] if hz else q[sl].T) for q in(N1,N2,N3,N4)]; col=(FY[sl] if hz else FX[sl].T)
                e=np.minimum(t,W-1-t); hw=.115*W if full else .06*W
                st=np.clip((hw+1.7*n1+1.0*n2-e)/5.,0,1)*(.82+.10*n1.clip(-1,1))
                x=(u/A*12)%1; rib=np.exp(-((x-.5)*A/12/1.6)**2); bil=np.cos(2*np.pi*(x-.5))
                b=1+.055*n3+.045*col.clip(-2,2)+.035*n1+.035*n4+.05*rib-.035*bil; b*=1-.30*np.clip((n3+.5*n1-1.1),0,1)
                C=np.array([168,143,110.])*b[...,None]; C+=np.stack([2*n3,0*n3,-3*n3],-1); C=C*(1-st[...,None])+np.array([62,54,47.])*(1+.14*n2)[...,None]*st[...,None]
                hh_=1.5*rib-2.4*bil+.20*n2-.9*st
                if not hz: C=C.transpose(1,0,2); hh_=hh_.T
                out[sl][m]=(C*(1-.42*(1-np.maximum(ao[sl],.55)))[...,None])[m]; H[sl][m]=hh_[m]; msk[sl][...,1][m]=226; msk[sl][...,2][m]=0
            elif met>=90: put(bronze if hh>.05 and hh<.13 and ss>.25 and nm_=={'65'} else iron,'bronze' if hh>.05 and hh<.13 and ss>.25 and nm_=={'65'} else 'iron')
            elif (hh<.035 or hh>.96) and ss>.6: put(red,'red'); painted[sl]|=m
            elif .02<hh<.095 and .28<ss<.65 and not (nm_=={'67'} and m.sum()>50000 and k==1 and ((s[sl]>.35)&(h[sl]>.25)&(h[sl]<.62)&(v[sl]>.12))[m].mean()>.15) and ((h[sl]<.03)&(s[sl]>.7)&(v[sl]>.4))[m].mean()<.05: put(wood,'wood')
            elif nm_<={'84','85','86'}: put(np.zeros((Z,Z),bool),'rope')
            else: put(painted,'painted')
            if nm_=={'67'} and k==1 and m.sum()>90000 and ((h[sl]>.25)&(h[sl]<.62)&(s[sl]>.25))[m].mean()>.15: pan[sl]|=m
        # ---- gilding
        mouth=drag&(ga(((h<.03)|(h>.93))*(s>.55)*(v<.5)*1.,3)>.6); eye=np.zeros((Z,Z),bool)
        if k==0: yy,xx=np.mgrid[0:Z,0:Z]; eye=(xx-484)**2+(yy-332)**2<52**2
        gd=drag&~mouth&~eye
        lb=ga(np.where(drag,L,0),28)/(ga(drag*1.,28)+1e-6); q=np.clip(.52+.62*(ga(L,.7)/(lb+4)-1),0,1); q=np.clip(q+.03*N1+.02*N2,0,1)
        gc=ramp(q,[0,.22,.5,.78,1],[(46,24,8),(104,62,20),(176,120,42),(224,170,78),(250,216,132)])
        orn=(painted|roof)&(h>.07)&(h<.165)&(s>.33)&(v>.36)&~red
        lo=ga(L,9); orn&=(L>lo*1.02)|(ga(orn*1.,4)>.6); orn=ga(orn*1.,1.)>.5; lb_,n=nd.label(orn); sz=nd.sum(orn,lb_,np.arange(1,n+1)); orn&=np.r_[False,sz>60][lb_]
        q2=np.clip(.55+.5*(L/(ga(np.where(orn,L,0),7)/(ga(orn*1.,7)+1e-6)+4)-1),0,1); gc2=ramp(q2,[0,.22,.5,.78,1],[(60,34,10),(118,72,24),(184,128,48),(226,174,82),(250,218,138)])
        for a,c in((gd,gc),(orn,gc2)): out[a]=(c*shade)[a]
        gold=gd|orn; msk[...,2]=np.where(drag|painted|roof,0,msk[...,2]); G_=ga(gold*1.,.7); msk[...,2]=np.maximum(msk[...,2],248*G_)
        rq=np.where(drag,q,q2); msk[...,1]=np.where(gold,np.clip(138-66*rq+5*N1,62,150),msk[...,1]); msk[...,1]=np.where(roof&~gold,np.clip(112+9*N1+.25*(60-L),90,150),msk[...,1]); msk[...,1]=np.where(mouth,110,msk[...,1])
        # ---- worn corners: raw wood, chipped paint, bare iron
        w=np.minimum(np.clip(.075*DEN,3,13),np.maximum(.085*NAR,2.2)); r=D/w; f=1.18-r+.42*N1+.26*N2+.12*N4; wear=np.clip(f*3,0,1); chip=np.clip((f-.38)*4,0,1); grime=np.exp(-((r-1.7)/.7)**2)*(lab>0)
        det_=np.clip(lum(out)/(ga(lum(out),5)+3),.55,1.45)[...,None]
        a=(wear*wood*.62)[...,None]; out=out*(1-a)+np.array([176,136,94.])*det_*shade*a; out*=(1-.22*grime*wood*(1-wear))[...,None]; msk[...,1]=np.where(wood,msk[...,1]+10*wear,msk[...,1]); H-=wood*wear*2.4*np.clip(1.3-r,0,1)
        a=(chip*red)[...,None]; out=out*(1-a)+np.array([128,90,56.])*det_*shade*a; msk[...,1]=np.where(red,msk[...,1]+30*chip,msk[...,1]); H-=red*chip*1.6
        det2=np.clip(L/(ga(np.where(iron,L,0),8)/(ga(iron*1.,8)+1e-6)+3),.6,1.7)
        spot=np.clip((N1+.5*N2-1.75)*2,0,1); bare=np.clip(np.maximum(np.clip((f-.05)*2.6,0,1),spot),0,1)
        ic=np.array([58,63,70.])*(det2*(1+.05*N1))[...,None]; ib=np.array([132,129,124.])*(det2*(1+.10*N2+.04*N1))[...,None]; b=bare[...,None]; new=(ic*(1-b)+ib*b); rust=np.clip((N3+.6*N1-1.0),0,1)[...,None]*.55*(1-b); new=(new*(1-rust)+np.array([104,58,32.])*rust)*shade
        out[iron]=new[iron]; msk[...,2]=np.where(iron,245*bare,msk[...,2]); msk[...,1]=np.where(iron,np.clip(158-62*bare+6*N1,80,185),msk[...,1]); H-=iron*bare*.8
        dt=np.clip(L/(ga(np.where(bronze,L,0),8)/(ga(bronze*1.,8)+1e-6)+3),.6,1.6); bz=ramp(np.clip(.5+.8*(dt-1)+.05*N1+.35*np.clip(f,0,1),0,1),[0,.5,1],[(66,44,24),(138,100,58),(214,170,108)])*shade
        out[bronze]=bz[bronze]; msk[...,2]=np.where(bronze,245,msk[...,2]); msk[...,1]=np.where(bronze,np.clip(112-26*np.clip(f,0,1)+6*N1,75,130),msk[...,1])
        # ---- player colour: green lattice ports and the green gable boards
        if k==1:
            gr=pan&(h>.24)&(h<.475)&(s>.22)&(v>.13)&~orn; ar_=nd.binary_closing(np.pad(gr,20),np.ones((15,15)))[20:-20,20:-20]&pan&~orn; blue=pan&(h>.468)&(h<.70)&(v>.10); hole=pan&(v<.09); ar_&=~nd.binary_dilation(nd.binary_opening((ga(blue*1.,7)>1.0*ga(gr*1.,7))&(ga(blue*1.,7)>.12),np.ones((11,11))),iterations=2)
            br=pan&(h<.09)&(s>.3)&(v>.2)&~orn; ar_&=~nd.binary_opening(br,np.ones((9,9))); lb_,n=nd.label(ar_); sz=nd.sum(ar_,lb_,np.arange(1,n+1)); tot=np.r_[0,np.bincount(lab.ravel(),minlength=lab.max()+1)[1:]]; own=np.r_[0,nd.maximum(tot[lab],lb_,np.arange(1,n+1))]; ar_=np.r_[False,sz>250][lb_]&~((np.r_[0,sz][lb_]<1500)&(own[lb_]>200000))
            det=np.clip(ga(ar_*1.,.6),0,1); ref=np.percentile(L[ar_&gr],60); x=np.clip(L/ref,0,1.25); bar=np.clip((x-.34)/.36,0,1); y=(16+(206*np.clip(.72+.28*x,0,1.08)-16)*bar)[...,None]*np.array([1.,.99,.965])*(1-.35*(1-ao))[...,None]
            out=out*(1-det[...,None])+y*det[...,None]; msk[...,1]=np.where(ar_,170,msk[...,1])
        # ---- normals
        g2=ga(L,1.1); big=.045*np.where(gd,1,0)*(g2-ga(L,7)); H=H+np.clip(big,-2.2,2.2)
        d=np.stack([-np.gradient(H,axis=1),np.gradient(H,axis=0)],-1)*.34; d[~nd.binary_erosion(lab>0,iterations=2)]=0
        z=np.clip(nr[...,2],.2,1); xy=nr[...,:2]/z[...,None]; xy[cloth]*=.25; n2=np.dstack([xy+d,np.ones((Z,Z))]); n2/=np.linalg.norm(n2,axis=-1,keepdims=True); n2=np.where((lab>0)[...,None],n2,nr)
        # bleed past island borders
        dist,idx=nd.distance_transform_edt(lab==0,return_indices=True); near=(lab==0)&(dist<8); I=tuple(idx)
        res={'BaseColor':out,'Masks':msk,'Normals':(n2+1)*127.5}
        for n_,a in res.items(): a=np.where(near[...,None],a[I],a); Image.fromarray(np.clip(a,0,255).round().astype('uint8')).save(f'tex/fin{k}_{n_}.png')
        det=np.where(near,det[I],det); d8=(np.clip(det,0,1)*255).round().astype('uint8'); Image.fromarray(np.dstack([d8,d8*0,d8*0])).save(f'tex/fin{k}_Details.png')
        print(k,dict(cnt),'gold',gold.mean().round(3),'player colour',(d8>127).mean().round(4),'partial',((d8>0)&(d8<255)).mean().round(5),'metal between',((msk[...,2]>30)&(msk[...,2]<220)&(lab>0)).mean().round(3))
if __name__=='__main__': run()
