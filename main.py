import json,os,sys
from urllib.request import urlopen,Request
E=os.environ.get("MAKEFUN_ENV_URL")or sys.exit(1)
A=[]
for q in range(64):
 r,f=q//8,q%8
 d=[]
 for dr,df in((1,-1),(1,1),(-1,-1),(-1,1)):
  s=q+dr*8+df;j=q+dr*16+df*2
  if 0<=s<64 and 0<=f+df<8:d.append((s,j if 0<=j<64 and 0<=f+df*2<8 else -1,dr))
 A.append(d)
T={};H={};N=[0];CAP=12000;Z=Exception
def jmps(b,side,q,pth,out):
 p=b[q];g=0
 for s,j,dr in A[q]:
  if p==side and dr!=(1 if side==1 else -1):continue
  m=b[s]
  if m and(m==4-side or m==5-side)and j>=0 and b[j]==0:
   b[q]=0;b[s]=0;b[j]=p;g=1
   if p==side and(j//8==7 if side==1 else j//8==0):out.append(pth+(j,))
   else:jmps(b,side,j,pth+(j,),out)
   b[j]=0;b[s]=m;b[q]=p
 if not g and len(pth)>1:out.append(pth)
def gen(b,side):
 c=[];m=[]
 for q in range(64):
  p=b[q]
  if p==side or p==side+1:
   jmps(b,side,q,(q,),c)
   if not c:
    for s,j,dr in A[q]:
     if p==side and dr!=(1 if side==1 else -1):continue
     if b[s]==0:m.append((q,s))
 return c or m
def apply(b,mv,side):
 p=b[mv[0]];b[mv[0]]=0;un=[(mv[0],p)]
 for a,c in zip(mv,mv[1:]):
  if abs(c-a)>10:mid=(a+c)//2;un.append((mid,b[mid]));b[mid]=0
 l=mv[-1]
 if p==side and(l//8==7 if side==1 else l//8==0):p=side+1
 un.append((l,b[l]));b[l]=p
 return un
def undo(b,un):
 for q,v in reversed(un):b[q]=v
def ev(b,side):
 s=0
 for q,p in enumerate(b):
  if p==1:s+=100+8*(q//8)
  elif p==3:s-=100+8*(7-q//8)
  elif p==2:s+=300
  elif p==4:s-=300
 return s if side==1 else -s
def qs(b,side,al,be,ply):
 N[0]+=1
 if N[0]>CAP:raise Z
 ms=gen(b,side)
 if not ms:return -100000+ply
 if len(ms[0])>2 or abs(ms[0][1]-ms[0][0])>10:
  o=4-side;bv=-10**9
  for m in sorted(ms,key=lambda m:-len(m)):
   un=apply(b,m,side);v=-qs(b,o,-be,-al,ply+1);undo(b,un)
   if v>bv:bv=v
   if bv>al:al=bv
   if al>=be:return be
  return bv
 st=ev(b,side)
 if st>=be:return be
 return st if st>al else al
def srch(b,side,d,al,be,ply):
 N[0]+=1
 if N[0]>CAP:raise Z
 ms=gen(b,side)
 if not ms:return -100000+ply
 if d<=0:return qs(b,side,al,be,ply)
 k=(tuple(b),side);e=T.get(k);a0=al
 if e and e[0]>=d:
  if e[2]==0:return e[1]
  if e[2]==1 and e[1]>al:al=e[1]
  elif e[2]==2 and e[1]<be:be=e[1]
  if al>=be:return e[1]
 o=4-side;bv=-10**9;bm=None
 ms=sorted(ms,key=lambda m:(-(len(m)>2 or abs(m[1]-m[0])>10),-H.get((m[0],m[-1]),0)))
 if e and e[3] in ms:ms.remove(e[3]);ms.insert(0,e[3])
 for m in ms:
  un=apply(b,m,side);v=-srch(b,o,d-1,-be,-al,ply+1);undo(b,un)
  if v>bv:bv=v;bm=m
  if bv>al:al=bv
  if al>=be:H[(m[0],m[-1])]=H.get((m[0],m[-1]),0)+d*d;break
 T[k]=(d,bv,0 if a0<bv<be else 1 if bv>=be else 2,bm)
 return bv
def parse(pos):
 f=pos.split();b=[0]*64
 for i,ch in enumerate(f[0]):
  r=i//4;fl=(i%4)*2+r%2;b[r*8+fl]={"b":1,"B":2,"w":3,"W":4}.get(ch,0)
 return b,1 if f[1]=="b" else 3
def sq(s):return(ord(s[0])-97)+(int(s[1])-1)*8
def choose(b,side,legal,plies=0):
 global CAP
 CAP=12000 if plies<80 else 8000 if plies<160 else 4000
 if len(legal)==1:return legal[0]
 T.clear()
 rms=[]
 for s in legal:
  pth=tuple(sq(s[i:i+2])for i in range(0,len(s),2))
  rms.append([s,pth,0])
 best=rms[0][0]
 for d in range(2,21):
  N[0]=0
  try:
   for r in rms:
    un=apply(b,r[1],side);r[2]=-srch(b,4-side,d-1,-10**9,10**9,1);undo(b,un)
   rms.sort(key=lambda r:-r[2]);best=rms[0][0]
  except Z:break
 return best
def post(p,body):
 r=Request(E+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 with urlopen(r)as x:return json.load(x)
while 1:
 g=post("/game",{})
 if g.get("status")=="done":break
 while g.get("status")=="your_move":
  b,side=parse(g["position"])
  mv=choose(b,side,g["legal_moves"],g.get("plies",0))
  try:g=post("/move",{"game":g["game"],"move":mv})
  except Exception:g=post("/move",{"game":g["game"],"move":g["legal_moves"][0]})
 print("game",g["game"],g.get("outcome"),g.get("reason"),file=sys.stderr)
print("done",g.get("wins"),g.get("draws"),g.get("losses"),file=sys.stderr)
