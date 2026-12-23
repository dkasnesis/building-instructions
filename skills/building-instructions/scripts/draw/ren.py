import http.server,threading,subprocess,tempfile,struct,math,shutil
from ld import *
from check_setup import browser
CH=browser() or sys.exit("No Edge or Chrome found")
def view(az,el):
    a,e=math.radians(az),math.radians(el)
    # world: LDraw (y down). cam x right, y up, z toward viewer
    F=np.diag([1,-1,-1.])  # y up, right handed
    Ry=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]])
    Rx=np.array([[1,0,0],[0,math.cos(e),-math.sin(e)],[0,math.sin(e),math.cos(e)]])
    return Rx@Ry@F
def rgb(h): return [int(h[i:i+2],16)/255 for i in(1,3,5)]
OV={0:"#23262a",15:"#f7f7f5",71:"#a3a9ad",72:"#6a6f73",191:"#fbab18",322:"#36aebf",27:"#b5d400",2:"#1f8a3b",4:"#d01712"}
def color(c):
    v,a=COL.get(c,("#cc00cc",255));return rgb(OV.get(c,v))+[1. if a>250 else .55]
def ecol(c):
    r,g,b,a=color(c);dark=(r+g+b)/3<.25
    return ([.62,.64,.66] if dark else [.09,.09,.10])+[1. if a==1 else .8]
def build(items,w,h,az=40,el=28,pad=.04,hl=0,lw=1.3,ss=3,fit=None,scale=None,zoomto=None):
    """items: (part,color,R,T,new)"""
    V=view(az,el);O={k:[] for k in"opon otk".replace(" ","")};G={k:[] for k in["op","on","ok","oh","tp","tn","tk","th"]};Ls={x:{k:[] for k in"abcdk"} for x in"eqfg"}
    for n,c,R,T,new in items:
        p=part(n);P=p["P"]@R.T+T;N=p["N"]@R.T
        cs=np.array([color(c if q==16 else int(q)) for q in p["C"]]);op=cs[:,3]>.99
        for m,x in((op,"o"),(~op,"t")):
            if m.any():
                k=m.sum();G[x+"p"].append(P[m].reshape(-1,3));G[x+"n"].append(N[m].reshape(-1,3));G[x+"k"].append(np.repeat(cs[m],3,0));G[x+"h"].append(np.full(k*3,float(new)))
        t=color(c)[3]<1;ek=ecol(c)
        for src,x in(("E","f" if t else "e"),("K","g" if t else "q")):
            q=p[src]
            if len(q):
                q=q@R.T+T;z=Ls[x];z["a"].append(q[:,0]);z["b"].append(q[:,1]);z["c"].append(q[:,2] if src=="K" else q[:,0]);z["d"].append(q[:,3] if src=="K" else q[:,0]);z["k"].append(np.tile(ek,(len(q),1)))
    allp=np.concatenate(G["op"]+G["tp"])@V.T
    f=allp if fit is None else fit@V.T
    lo,hi=f.min(0),f.max(0);cx,cy=(lo+hi)[:2]/2
    s=min(w*(1-2*pad)/(hi[0]-lo[0]),h*(1-2*pad)/(hi[1]-lo[1])) if scale is None else scale
    zl,zh=allp[:,2].min()-50,allp[:,2].max()+50
    M=np.eye(4);M[:3,:3]=np.diag([2*s/w,2*s/h,-2/2000.])@V;M[:3,3]=[-cx*2*s/w,-cy*2*s/h,(zl+zh)/2000.]
    arr=[];b=b""
    def add(k,l):
        nonlocal b
        a=np.concatenate(l).astype("<f4").ravel() if l else np.zeros(0,"<f4");arr.append((k,len(a)));b+=a.tobytes()
    for k in G:add(k,G[k])
    for x in Ls:
        for k in Ls[x]:add(x+k,Ls[x][k])
    H=json.dumps(dict(w=w,h=h,ss=ss,M=M.T.ravel().tolist(),V=V.T.ravel().tolist(),lw=lw,hl=hl,arr=arr)).encode();H+=b" "*(-len(H)%4)
    return struct.pack("<I",len(H))+H+b,s
def render(jobs,timeout=100):
    """jobs: {outfile: callable->bytes}"""
    ks=list(jobs);it=iter(range(len(ks)));lk=threading.Lock();done=threading.Event();err=[];n=[0];html=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"page.html"),"rb").read();W=3
    class S(http.server.BaseHTTPRequestHandler):
        def log_message(s,*a):pass
        def o(s,b,t="application/octet-stream"):
            s.send_response(200);s.send_header("Content-Type",t);s.send_header("Content-Length",str(len(b)));s.end_headers();s.wfile.write(b)
        def do_GET(s):
            if s.path=="/":s.o(html,"text/html")
            elif s.path=="/next":
                with lk:i=next(it,None)
                s.o(json.dumps(i).encode())
            elif s.path.startswith("/d/"):
                try:s.o(jobs[ks[int(s.path[3:])]]())
                except Exception as e:
                    import traceback;err.append(traceback.format_exc());done.set();raise
            elif s.path=="/done":
                n[0]+=1;s.o(b"")
                if n[0]>=1:done.set()
            else:s.send_error(404)
        def do_POST(s):
            b=s.rfile.read(int(s.headers["Content-Length"]))
            if s.path=="/err":err.append(b.decode())
            else:open(ks[int(s.path[3:])],"wb").write(b)
            s.o(b"")
    sv=http.server.ThreadingHTTPServer(("127.0.0.1",0),S);threading.Thread(target=sv.serve_forever,daemon=True).start()
    td=tempfile.mkdtemp();p=subprocess.Popen([CH,"--headless=new","--no-first-run","--disable-extensions","--user-data-dir="+td,"--ignore-gpu-blocklist","--enable-unsafe-swiftshader",f"http://127.0.0.1:{sv.server_port}/"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    ok=done.wait(timeout);p.terminate();p.wait();sv.shutdown();shutil.rmtree(td,ignore_errors=True)
    if err or not ok:raise SystemExit("render failed: "+"\n".join(err or["timeout"]))
