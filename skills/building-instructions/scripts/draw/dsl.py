from ren import *
AX={"x":(1,0,0),"y":(0,1,0),"z":(0,0,1),"-x":(-1,0,0),"-y":(0,-1,0),"-z":(0,0,-1)}
def M(x=None,y=None,z=None):
    """rotation from images of two axes"""
    v={k:(np.array(AX[a] if isinstance(a,str) else a,float) if a is not None else None) for k,a in(("x",x),("y",y),("z",z))}
    if v["x"] is None:v["x"]=np.cross(v["y"],v["z"])
    if v["y"] is None:v["y"]=np.cross(v["z"],v["x"])
    if v["z"] is None:v["z"]=np.cross(v["x"],v["y"])
    R=np.stack([v["x"],v["y"],v["z"]],1);assert abs(np.linalg.det(R)-1)<1e-6,R;return R
I=np.eye(3)
def Ry(d):
    a=math.radians(d);c,s=math.cos(a),math.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(d):
    a=math.radians(d);c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def Rx(d):
    a=math.radians(d);c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def P(n,c,x,y,z,R=I):
    if isinstance(R,(int,float)):R=Ry(R)
    return (n,c,R,np.array([x,y,z],float))
def X(items,R,T):
    T=np.array(T,float);return [(n,c,R@r,R@t+T) for n,c,r,t in items]
class Model:
    def __init__(s):s.a={};s.steps=[]
    def step(s,name,new,az=-40,el=28,note=None,box=None,**k):
        old=list(s.a.get(name,[]));s.a[name]=old+list(new)
        s.steps.append(dict(old=old,new=list(new),az=az,el=el,note=note,box=box or [(n,c) for n,c,_,_ in new],k=k))
    def attach(s,name,sub,R,T,az=-40,el=28,note=None,baz=None,bel=28,**k):
        it=s.a[sub] if isinstance(sub,str) else sub
        s.step(name,X(it,R,T),az,el,note,box=("asm",it,az if baz is None else baz,bel),**k)
