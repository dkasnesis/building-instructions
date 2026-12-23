import os,json,sys,numpy as np,functools,pickle
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),".."))
from check_setup import lego
L=lego() or sys.exit("The LEGO part shapes are not on this computer. They come with BrickLink Studio (free): https://www.bricklink.com/v3/studio/download.page")
CACHE=os.path.expanduser("~/.claude/building-instructions/partcache")
D=[L+"/parts",L+"/p",L+"/UnOfficial/parts",L+"/UnOfficial/p"]
COL={}
for l in open(L+"/LDConfig.ldr",encoding="utf8",errors="ignore"):
    t=l.split()
    if len(t)>8 and t[1]=="!COLOUR":
        a=int(t[t.index("ALPHA")+1]) if "ALPHA" in t else 255
        COL[int(t[t.index("CODE")+1])]=(t[t.index("VALUE")+1],a)
def find(n):
    n=n.lower().replace("\\","/")
    for d in D:
        p=d+"/"+n
        if os.path.exists(p): return p
    raise FileNotFoundError(n)
@functools.lru_cache(None)
def lines(n):
    out=[]
    for l in open(find(n),encoding="utf8",errors="ignore"):
        t=l.split()
        if t and t[0] in "12345" and len(t[0])==1:
            if t[0]=="1": out.append((1,int(t[1],0),np.array(list(map(float,t[2:14]))),' '.join(t[14:])))
            else: out.append((int(t[0]),int(t[1],0),np.array(list(map(float,t[2:2+{2:6,3:9,4:12,5:12}[int(t[0])]]))).reshape(-1,3),None))
    return out
def flat(n,R,T,c,tri,edg,con):
    for k,col,v,s in lines(n):
        cc=c if col in(16,24) else col
        if k==1: 
            try: flat(s,R@v[3:].reshape(3,3),R@v[:3]+T,cc,tri,edg,con)
            except FileNotFoundError as e: print("missing",e,file=sys.stderr)
        else:
            w=v@R.T+T
            if k==2: edg.append(w)
            elif k==5: con.append(w)
            elif k==3: tri.append((cc,w))
            else: tri.append((cc,w[[0,1,2]]));tri.append((cc,w[[0,2,3]]))
def part(n):
    os.makedirs(CACHE,exist_ok=True);f=f"{CACHE}/{n}.pkl"
    if os.path.exists(f): return pickle.load(open(f,"rb"))
    tri,edg,con=[],[],[]
    flat(n+".dat",np.eye(3),np.zeros(3),16,tri,edg,con)
    P=np.array([t for _,t in tri]);C=np.array([c for c,_ in tri])
    N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);A=np.linalg.norm(N,axis=1)
    ok=A>1e-6;P,C,N,A=P[ok],C[ok],N[ok],A[ok];N/=A[:,None]
    # smooth normals: average faces sharing a vertex within 35deg (winding-agnostic)
    from collections import defaultdict
    key=np.round(P*20).astype(int);d=defaultdict(list)
    for i in range(len(P)):
        for j in range(3): d[tuple(key[i,j])].append(i)
    VN=np.zeros_like(P)
    for i in range(len(P)):
        for j in range(3):
            q=np.unique(d[tuple(key[i,j])]);dt=N[q]@N[i];m=np.abs(dt)>0.82
            s=(N[q][m]*np.sign(dt[m])[:,None]*np.minimum(A[q][m],50)[:,None]).sum(0);VN[i,j]=s/np.linalg.norm(s)
    r=dict(P=P,C=C,N=VN,E=np.array(edg).reshape(-1,2,3),K=np.array(con).reshape(-1,4,3))
    q=f"{f}.{os.getpid()}";pickle.dump(r,open(q,"wb"));os.replace(q,f);return r
