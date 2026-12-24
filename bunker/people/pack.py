# Packs the Blender export (<name>_all.npz + textures) into residents.js and visitors.js next to this script.
# Usage: python3 pack.py <export folder>   (needs numpy and Pillow)
import numpy as np, base64, json, io, gzip, os, sys
from PIL import Image
E=os.path.join(sys.argv[1],''); HERE=os.path.dirname(os.path.abspath(__file__))
def srgb(n,s=None,m='RGB'):
    i=Image.open(E+n+'.png').convert(m); i=i.resize((s,s),Image.LANCZOS) if s else i; return np.asarray(i,float)/255
def img(a,m='RGB'): return Image.fromarray(np.clip(a*255+.5,0,255).astype('uint8'),m)
def b64(im,fmt,**k): f=io.BytesIO(); im.save(f,fmt,**k); return 'data:image/%s;base64,'%fmt.lower()+base64.b64encode(f.getvalue()).decode()
lum=lambda a:(a[...,:3]@[.3,.59,.11])[...,None]
rg=np.random.default_rng(3)
def noise(s):
    n=np.zeros((s,s))
    for k,a in((24,.5),(96,.3),(384,.2)): n+=a*np.asarray(Image.fromarray((rg.random((k,k))*255).astype('uint8')).resize((s,s),Image.BICUBIC))/255
    return n[...,None]
def ao(n,s):
    a=srgb(n+'_aom',s,'LA'); return np.where(a[...,1]>.5,a[...,0],1)[...,None]*.65+.35
def pants(l,c,n): return np.array(c)*(.3+1.25*l)*(.82+.36*n)
S=1024; yy,xx=np.mgrid[0:S,0:S]/S; xx=xx[...,None]; yy=yy[...,None]
def suit05(jk,sh,pt):
    d=srgb('male_casualsuit05_dif',S); l=lum(d); n=noise(S); sat=(d.max(2)-d.min(2))[...,None]; jean=(d[...,2]-d[...,0])[...,None]>.035
    jac=(sat<.075)&(l>.17)&~jean&~((l>.45)&(xx>.5)&(yy<.6)); c=np.where(jean,pants(l,pt,n),np.where(jac,np.array(jk)*(l/.31)**1.2*(.84+.32*n),lum(d)*np.array(sh)*1.6+.02)); return b64(img(c*ao('male_casualsuit05',S)),'JPEG',quality=82)
def suit02(top,pt):
    d=srgb('male_casualsuit02_dif',S); l=lum(d); n=noise(S); p=(yy>.408)&(xx<.785)&(np.abs(d-d[5,S//2]).sum(2)[...,None]>.06)
    knit=.9+.1*np.sin(xx*S*1.25)*np.sin(yy*S*.6+np.sin(xx*S*1.25)); return b64(img(np.where(p,pants(l,pt,n),np.array(top)*knit*(.84+.3*n))*ao('male_casualsuit02',S)),'JPEG',quality=82)
def suit01(top,pt):
    d=srgb('male_casualsuit01_dif',S); l=lum(d); n=noise(S); p=(xx>.35)&(xx<.7); check=1-.28*((np.sin(xx*S*.21)>.55)|(np.sin(yy*S*.21)>.55)); return b64(img(np.where(p,pants(l,pt,n)*1.1,np.array(top)*(l/.28)*check*(.85+.3*n))*ao('male_casualsuit01',S)),'JPEG',quality=82)
def suit03(top,pt):
    d=srgb('male_casualsuit03_dif',S); l=lum(d); n=noise(S); jean=(d[...,2]-d[...,0])[...,None]>.03; return b64(img(np.where(jean,pants(l,pt,n),np.array(top)*(.62+.7*l)*(.84+.3*n))*ao('male_casualsuit03',S)),'JPEG',quality=82)
def work():
    s=1536; d=srgb('male_worksuit01_dif',s); l=lum(d); n=noise(s); de=np.clip((((d[...,2]-d[...,0])[...,None])-.08)/.12,0,1); sh=(l>.9)*(1-de); w=(.5+.5*np.sin(np.arange(s)*2.1))[None,:,None]*.03
    c=d*(1-de)*(1-sh)+de*(np.array([.235,.245,.215])*(.35+1.15*l)*(.8+.4*n)+(n>.62)*np.array([.03,.02,.005]))+sh*(np.array([.47,.445,.385])*(.84+.3*n)-w); return b64(img(c*ao('male_worksuit01',s)),'JPEG',quality=82)
nrm=lambda n:b64(Image.open(E+n+'_nor.png').convert('RGB').resize((1024,1024),Image.LANCZOS),'JPEG',quality=82)
def skin(n,s,k=.93,sat=1): a=srgb(n,s); l=lum(a); return b64(img((l+(a-l)*sat)*k),'JPEG',quality=83)
def hair(n,s=768): a=srgb(n+'_dif',s,'RGBA'); l=lum(a); v=np.median(l[a[...,3]>.6]); a[...,:3]=np.clip((l/v)**.9*.5,0,1); return b64(img(a,'RGBA'),'WEBP',quality=80)
R=dict(skinM=skin('middleage_lightskinned_male_diffuse2',2048),skinF=skin('young_lightskinned_female_diffuse3',2048,.95),work=work(),workN=nrm('male_worksuit01'),knit=suit02([.45,.17,.115],[.21,.205,.19]),knitN=nrm('male_casualsuit02'),
 shoe=b64(img(srgb('shoes03_dif',512)*1.5+np.array([.105,.08,.06])),'JPEG',quality=82),eye=b64(Image.open(E+'low-poly_dif.png').convert('RGB').resize((256,256),Image.LANCZOS),'JPEG',quality=88),
 browM=b64(Image.open(E+'eyebrow010_dif.png').resize((256,256),Image.LANCZOS),'WEBP',quality=85),browF=b64(Image.open(E+'eyebrow008_dif.png').resize((256,256),Image.LANCZOS),'WEBP',quality=85),short02=hair('short02'),pony=hair('ponytail01'))
V=dict(skinF2=skin('middleage_lightskinned_female_diffuse',1536),skinD=skin('young_darkskinned_male_diffuse',1536,1.1),skinO=skin('old_lightskinned_male_diffuse2',1536,.95,.72),jacket0=suit05([.44,.35,.235],[.5,.5,.47],[.25,.27,.31]),jacket1=suit05([.25,.32,.37],[.62,.56,.46],[.30,.255,.2]),jacket4=suit05([.33,.2,.235],[.68,.6,.42],[.235,.225,.2]),jacketN=nrm('male_casualsuit05'),
 shirt=suit01([.44,.17,.12],[.27,.27,.25]),shirtN=nrm('male_casualsuit01'),plain=suit03([.42,.43,.29],[.30,.265,.21]),plainN=nrm('male_casualsuit03'),short01=hair('short01'),short04=hair('short04'))
BN=['hip','spine','chest','neck','head','uaL','faL','haL','uaR','faR','haR','thL','shL','ftL','thR','shR','ftR']
CAST=dict(
 junho=('Junho',1.06,'residents',dict(body='skinM',eyebrow010='browM',short02='short02',male_worksuit01='work'),0x4c423a),
 seoyeon=('Seoyeon',1.055,'residents',dict(body='skinF',eyebrow008='browF',ponytail01='pony',male_casualsuit02='knit'),0x54402f),
 visitor0=('Visitor0',1.035,'visitors',dict(body='skinM',eyebrow010='browM',short02='short02',male_casualsuit05='jacket0'),0x6e543c),
 visitor1=('Visitor1',1.0,'visitors',dict(body='skinF2',eyebrow008='browF',ponytail01='pony',male_casualsuit05='jacket1'),0xa9825a),
 visitor2=('Visitor2',.98,'visitors',dict(body='skinD',eyebrow010='browM',short01='short01',male_casualsuit01='shirt'),0x3a3634),
 visitor3=('Visitor3',1.045,'visitors',dict(body='skinO',eyebrow010='browM',short04='short04',male_casualsuit03='plain'),0xc9c5bd),
 visitor4=('Visitor4',1.04,'visitors',dict(body='skinM',eyebrow010='browM',short04='short04',male_casualsuit05='jacket4'),0x5e4c3c))
MAT={'body':'skin','low-poly':'eye','shoes03':'shoe'}; NM=dict(work='workN',knit='knitN',jacket0='jacketN',jacket1='jacketN',jacket4='jacketN',shirt='shirtN',plain='plainN')
out={'residents':{},'visitors':{}}
for key,(nm,SC,grp,tx,hc) in CAST.items():
    z=np.load(E+nm+'_all.npz'); G=lambda k,a:z[f'{k}|{a}']; J=dict(zip(z['J|names'],z['J|pos'])); parts=sorted({k.split('|')[0] for k in z.files}-{'J'}); UP=-G('shoes03','co')[:,2].min()
    conv=lambda p:np.stack([p[:,0],p[:,2],-p[:,1]],1)
    def pos(p): q=conv(np.atleast_2d(np.asarray(p,float))); q[:,1]+=UP; return q*SC
    a,b,c=J['spine_01'],J['spine_03'],J['neck']; P=dict(hip=J['pelvis'],spine=(0,.03,a[2]+.021),chest=(0,.03,b[2]+.225*(c[2]-b[2])),neck=J['neck'],head=(0,J['head'][1]+.014,J['head'][2]),**{k:J[k] for k in('ua','fa','ha','th','sh','ft')}); JO={k:[round(float(v),4) for v in pos(p)[0]] for k,p in P.items()}
    blob=b''; ps=[]
    def add(arr):
        global blob
        while len(blob)%4: blob+=b'\0'
        o=len(blob); blob+=arr.tobytes(); return o
    for k in parts:
        co,W,uv,ln,lv,tr=(G(k,q) for q in('co','W','uv','ln','lv','tr')); W=W/W.sum(1,keepdims=True)
        if k=='body':
            hw=W[:,[BN.index('haL'),BN.index('haR')]].sum(1); hd=W[:,[3,4]].sum(1); nk=J['neck'][2]; ha=np.array(J['ha']); el=np.array(J['fa']); t=((np.c_[abs(co[:,0]),co[:,1:]]-el)@(ha-el))/((ha-el)@(ha-el)); arm=W[:,[6,9]].sum(1)
            keep=(hw>.05)|(hd>.05)|((co[:,2]>nk-.16)&(abs(co[:,0])<.13))|((arm>.5)&(t>.72))
            if key=='junho': keep|=(W[:,[5,6,8,9]].sum(1)>.4)
            tr=tr[keep[lv[tr]].all(1)]
        ix=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,ix,1); w/=w.sum(1,keepdims=True); qw=np.round(w*255).astype(int); qw[:,0]+=255-qw.sum(1)
        u=np.unique(tr); mp=np.full(len(lv),-1); mp[u]=np.arange(len(u)); lv2=lv[u]; Q=np.round(pos(co[lv2])*10000).astype('<i2'); N=np.clip(np.round(conv(ln[u])*127),-127,127).astype('i1'); U=np.round(np.clip(uv[u],0,1)*65535).astype('<u2')
        _,first,inv=np.unique(np.concatenate([lv2[:,None],N.astype(int)//8,U.astype(int)],1),axis=0,return_index=True,return_inverse=True); idx=inv.ravel()[mp[tr]].astype('<u2'); nv=len(first); assert nv<65536
        t=tx.get(k) or {'low-poly':'eye','shoes03':'shoe'}[k]; mt=MAT.get(k) or ('brow' if 'brow' in k else 'cloth' if k.startswith('male_') else 'hair')
        p=dict(m=mt,t=t,n=nv,i=int(idx.size),o=[add(Q[first]),add(np.concatenate([N[first],np.zeros((nv,1),'i1')],1)),add(U[first]),add(ix[lv2][first].astype('u1')),add(qw[lv2][first].astype('u1')),add(idx)])
        if t in NM: p['nm']=NM[t]
        if mt=='hair': p['c']=hc
        ps.append(p)
    d=lambda q,r:float(np.linalg.norm(np.array(JO[q])-JO[r])); top=max(pos(G(k,'co'))[:,1].max() for k in parts)
    out[grp][key]=dict(joints=JO,leg=[round(d('th','sh'),4),round(d('sh','ft'),4),JO['ft'][1],round(JO['hip'][1]-JO['th'][1],4)],parts=ps,bin=base64.b64encode(gzip.compress(blob,9,mtime=0)).decode()); print(key,round(top,3),sum(p['i']//3 for p in ps),len(out[grp][key]['bin'])//1000,'KB')
for g,T in(('residents',R),('visitors',V)):
    js='// Generated by people/pack.py from bunker_people.blend (MPFB + MakeHuman system assets, CC0). Do not edit by hand.\n(window.BUNKER_PEOPLE ||= { tex: {}, cast: {} }); Object.assign(BUNKER_PEOPLE.tex, '+json.dumps(T,separators=(',',':'))+'); Object.assign(BUNKER_PEOPLE.cast, '+json.dumps(out[g],separators=(',',':'))+');\n'
    open(os.path.join(HERE,g+'.js'),'w').write(js); print(g,round(len(js)/1e6,2),'MB',{k:len(v)//1000 for k,v in T.items()})
