# Winter sleigh, 99 pieces. Model by meihybricks (youtube.com/watch?v=SQPnVykLtog), redrawn step by step. Colours are LDraw numbers.
from dsl import *
W,K,LB,DB,OR,AZ,LI,GR,RD,TB=15,0,71,72,191,322,27,2,4,41
m=Model();B="base"
m.step(B,[P("19071c01",LB,0,0,0)]+[P("3001",OR,-60,y,20,90) for y in(0,-24,-48)],az=40)
m.step(B,[P("3701",LI,-70,24,20,90),P("3003",K,-60,48,0),P("3003",K,-60,48,40)],az=40)
m.step(B,[P("3001",AZ,20,-24,20,90),P("3001",AZ,20,-48,20,90)])
mz=M(z="-x",y="y")
m.step(B,[P("3020",OR,-60,-56,20,90),P("21980",W,-60,-112,20,mz),P("4519",LB,-30,-86,20)],note="Σύνδεσε το καλώδιο του μοτέρ στο Smarthub")
A="arm"
m.step(A,[P("32064b",DB,-10,0,20,90),P("32064b",DB,10,0,20,90),P("4032b",K,0,24,40)],az=-140)
m.step(A,[P("4287",LI,-10,0,50,180),P("4287",LI,10,0,50,180)],az=-140)
m.step(A,[P("3710",W,-10,-8,40,90),P("3710",W,10,-8,40,90),P("3023",W,0,-8,90)],az=-140)
F=np.diag([1.,-1,-1])
m.attach(B,A,F,(-20,-76,40),baz=-140,note="Γύρισέ το ανάποδα και πέρασέ το στον άξονα του μοτέρ",tw=1)
m.step(B,[P("3666",W,-100,-112,70),P("3666",W,-100,-112,90),P("3034",GR,-60,-120,60,90)])
m.step(B,[P("60474",AZ,-120,-120,80),P("20844",W,-120,-144,80)],note="Σύνδεσε το καλώδιο του αισθητήρα στο Smarthub")
bz=M(x="z",y="y")
m.step(B,[P("57909",DB,-60,-104,80,bz)])
m.step(B,[P("3010",AZ,10,-72,20,90),P("3010",AZ,30,-72,20,90)])
m.step(B,[P("3795",OR,20,-80,40,90),P("3001",OR,20,-104,20,90),P("57909",DB,20,-104,80,bz)])
m.step(B,[P("3020",OR,20,-112,20,90),P("4032b",GR,20,-112,80)])
m.step(B,[P("3034",GR,20,-120,60,90),P("3743",W,30,-128,20,90),P("3743",W,30,-128,100,90)])
zc=20
H="hinge";sk=M(x="-z",y="y")
m.step(H,[P("3795",OR,-10,48,zc),P("3003",AZ,-10,24,zc)],az=-40)
m.step(H,[P("92013",TB,30,24,zc,sk),P("92013",TB,-50,24,zc,sk)],az=-40)
bl=np.array([-10,34,zc-40.]);bw=np.array([-20,-94,120.])
# tilt so the far end of the ramp rests on the floor (y=72)
dz,dy=320-bl[2],16-bl[1]
th=min(np.arange(5,60,.05),key=lambda t:abs(dz*math.sin(math.radians(t))+dy*math.cos(math.radians(t))-166))
RT=Rx(-th);TT=bw-RT@bl
m.attach(B,H,RT,TT,az=-140,baz=-40,note="Τα δύο μπαλάκια κουμπώνουν στις υποδοχές")
Q="ramp";v=dict(az=-140,el=30)
m.step(Q,[P("32059",LI,10,8,40,180),P("32059",LI,10,8,280),P("4282",K,50,0,160,90),P("4282",K,-50,0,160,90)],**v)
FL=dict(flip=True);vf=dict(az=-40,el=30)
m.step(Q,[P("3710",W,-60,8,40,90),P("3710",W,-60,8,280,90)],**vf,**FL)
m.step(Q,[P("3666",W,-10,16,50 if 1 else 10),P("3666",W,-10,16,70 if 1 else 30),P("4032b",K,-50,16,280)],**vf,**FL)
m.step(Q,[P("4162",LB,x,-8,z,90) for x in(40,-40) for z in(80,240)],**v)
m.step(Q,[P("3703",LI,x,-24,160,90) for x in(60,-60)],**v)
m.step(Q,[P("60479",W,x,-32,200,90) for x in(60,-60)],**v)
m.step(Q,[P("3743",W,x,-32,40,90) for x in(60,-60)],**v)
m.attach(B,Q,RT,TT,az=-140,el=26,baz=-140,bel=30)
Z="sled";s=dict(az=-140,el=30);sb=dict(az=-40,el=30)
m.step(Z,[P("3020",OR,0,8,40),P("3795",OR,20,0,60,90),P("3795",OR,-20,0,60,90)],**s)
m.step(Z,[P("3665",OR,x,-24,10) for x in(-30,-10,10,30)],**s)
m.step(Z,[P("85984",OR,20,0,110,180),P("85984",OR,-20,0,110,180),P("4286",OR,30,-24,30,180),P("4286",OR,-30,-24,30,180)],**s)
m.step(Z,[P("44728",W,0,-32,-10),P("15535",DB,0,-12,-32,M(x="x",y="z"))],**sb)
m.step(Z,[P("3069b",AZ,30,-32,20,90),P("3069b",AZ,-30,-32,20,90),P("93273",AZ,0,-24,-10,90)],**sb)
m.step(Z,[P("92013",TB,0,-24,40,M(x="z",y="y")),P("18674",W,0,-32,40)],**s)
# steering bar: connector #3 lies flat, both arms swept 11.25 deg forward
a=math.radians(11.25)
d1=np.array([math.cos(a),0,math.sin(a)]);d2=np.array([-math.cos(a),0,math.sin(a)])
# local arm1=-z ; arm2=(0,-s,c) ; hole axis x -> world y
zl=-d1;ex=np.array([0,1.,0]);R3=np.stack([ex,np.cross(zl,ex),zl],1)
arm2=R3@np.array([0,-math.sin(math.radians(22.5)),math.cos(math.radians(22.5))])
if np.dot(arm2,d2)<.99:
    ex=-ex;R3=np.stack([ex,np.cross(zl,ex),zl],1);arm2=R3@np.array([0,-math.sin(math.radians(22.5)),math.cos(math.radians(22.5))])
assert np.dot(arm2,d2)>.99,arm2
c0=np.array([0,-42,40.])
m.step(Z,[P("32062",RD,*(c0+30*d1),M(x=d1,y="y")),P("32062",RD,*(c0+30*d2),M(x=d2,y="y")),P("32016",AZ,*c0,R3)],**s)
m.step(Z,[P("98138p07",W,0,-66,58,M(x="-x",y="-z")),P("87087",W,0,-76,40,180),P("4728",RD,0,-100,40)],**s)
m.step(Z,[P("3023",W,30,16,40,90),P("3023",W,-30,16,40,90),P("18746",OR,30,24,40),P("18746",OR,-30,24,40)],az=-140,el=16)
sl=np.array([0,-40,90.])
m.attach(B,Z,RT,RT@sl+TT,az=-140,el=26,baz=-140)
X_="tree"
s=dict(az=-30,el=22)
m.step(X_,[P("3004",AZ,0,0,0),P("3023",W,0,-8,0)],**s)
xp=M(z="-x",y="y");xm=M(z="x",y="y")
m.step(X_,[P("4286",OR,10,-32,0,xp),P("4286",OR,-10,-32,0,xm),P("3023",W,0,-40,0)],**s)
m.step(X_,[P("3040b",LI,10,-64,0,xp),P("3040b",LI,-10,-64,0,xm),P("3023",W,0,-72,0)],**s)
m.step(X_,[P("3040b",LI,10,-96,0,xp),P("3040b",LI,-10,-96,0,xm)],**s)
m.step(X_,[P("18674",W,0,-104,10),P("32474",OR,0,-116.8,10)],**s)
TZ,TX=0,-70
m.attach(B,X_,M(x="z",y="y"),(TX,-144,TZ),az=-140,el=26,baz=-30,bel=22)
m.step(B,[],az=-140,el=26,box=[],final=True)
HERO=(-140,24);SIDES=[(-60,24),(120,24)]   # views (turn, height) for the cover
