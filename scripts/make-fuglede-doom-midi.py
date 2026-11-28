"""Original 72-step spectral-canon riff, B minor, 3/4 at 72 BPM.
Six shifted voices partition each 72-step cycle. Four repetitions provide
intro, verse, heavier variation, and outro; the tiling onsets are unchanged.
"""
import struct,sys,math
from collections import Counter
from pathlib import Path
A=(0,1,5,6,12,25,29,36,42,48,49,53);B=(0,2,10,18,56,64);L=(0,1,5,9,28,32,36,37,41,45,64,68)
N=72;PPQ=480;STEP=120;REPEATS=4;END=N*STEP*REPEATS;BPM=72
assert Counter((a+b)%N for a in A for b in B)==Counter(range(N))
assert all(N//math.gcd(N,x-y) in (2,8,9,18,72) for x in L for y in L if x!=y)
# The rhythm is exact; the pitch mapping and arrangement are artistic.
# Six spectral coordinates yield the 6 bar harmonic root progression.
scale=(0,2,3,5,7,8,10);roots=tuple(scale[L[i]%7] for i in (0,2,4,5,7,11))
# [B,G,B,F#,D,G] using spectrum residues, with the final attack returning B.

def vlq(n):
 out=[n&127];n>>=7
 while n:out.append(128|(n&127));n>>=7
 return bytes(reversed(out))
def meta(t,b):return bytes((255,t))+vlq(len(b))+b
def track(name,e):
 e=[(0,-1,meta(3,name.encode())),*e,(END,100,meta(0x2f,b''))];last=0;d=bytearray()
 for t,k,b in sorted(e,key=lambda x:(x[0],x[1])):
  assert last<=t<=END;d+=vlq(t-last)+b;last=t
 return b'MTrk'+struct.pack('>I',len(d))+d
def note(ev,ch,n,t,d,v):
 assert 0<=n<128 and t+d<=END and 0<d
 ev.extend([(t,2,bytes([0x90|ch,n,v])),(t+d,1,bytes([0x80|ch,n,0]))])
def shape(ch,program,pan,vol):return [(0,0,bytes([0xc0|ch,program])),(0,0,bytes([0xb0|ch,10,pan])),(0,0,bytes([0xb0|ch,7,vol]))]
con=[(0,0,meta(0x51,round(60e6/BPM).to_bytes(3,'big'))),(0,0,meta(0x58,bytes([3,2,24,8]))),(0,0,meta(0x59,bytes([2,1]))),(0,0,meta(1,b'Original 72-step tiling canon; 6 shifts partition each 6-bar cycle; B minor artistic pitch mapping.'))]
for j,name in enumerate(['I - Invocation','II - Weight','III - Fracture','IV - Return']):con.append((j*N*STEP,0,meta(6,name.encode())))
tracks=[track('Fuglede 72 - B minor doom canon',con)]
configs=[(0,30,28,100,'Guitar L - motif A'),(1,30,100,88,'Guitar R - A+2'),(2,33,64,105,'Bass - A+10'),(9,None,64,100,'Kick - A+18'),(9,None,64,100,'Snare and toms - A+56'),(9,None,64,100,'Cymbal - A+64')]
for lane,(ch,prog,pan,vol,name) in enumerate(configs):
 seq=sorted((a+B[lane])%N+r*N for r in range(REPEATS) for a in A)
 ev=shape(ch,prog,pan,vol) if prog is not None else []
 for i,t in enumerate(seq):
  local=t%N;cycle=t//N;bar=local//12;beat=local%4==0;down=local%12==0;gap=(seq[i+1] if i+1<len(seq) else N*REPEATS)-t;pos=t*STEP
  vel=min(127,(112 if down else 102 if beat else 80)+[0,3,8,-3][cycle]);root=roots[bar] if cycle in (1,2) else (0 if bar<4 else roots[bar]);
  if bar==5 and local%12>=8:root=0
  if lane==0:
   n=35+root; dur=min(gap*STEP-4,STEP*(4 if down or cycle==3 else 2 if beat else 1)-4,END-pos);note(ev,ch,n,pos,max(1,dur),vel);note(ev,ch,n+7,pos,max(1,dur),max(50,vel-7));
   if cycle==2 and beat:note(ev,ch,n+12,pos,max(1,dur),max(45,vel-14))
  elif lane==1:
   n=47+root+(12 if cycle==2 and local%12==6 else 0);dur=min(gap*STEP-5,STEP*(3 if beat else 1)-5,END-pos);note(ev,ch,n,pos,max(1,dur),max(55,vel-10));note(ev,ch,n+7,pos,max(1,dur),max(45,vel-17))
  elif lane==2:
   n=35+root;dur=min(gap*STEP-3,STEP*(5 if beat else 2)-3,END-pos);note(ev,ch,n,pos,max(1,dur),vel)
  else:
   pitch=36 if lane==3 else (38 if local%12 in (4,8) else (41,43,45)[bar%3]) if lane==4 else (49 if down or (cycle==2 and beat) else 42)
   note(ev,ch,pitch,pos,min(60,END-pos),vel)
 tracks.append(track(name,ev))
assert Counter((a+b)%N+r*N for r in range(REPEATS) for a in A for b in B)==Counter(range(N*REPEATS))
out=Path(sys.argv[1] if len(sys.argv)>1 else 'Fuglede_72_Doom_Canon.mid');out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(b'MThd'+struct.pack('>IHHH',6,1,len(tracks),PPQ)+b''.join(tracks));print(out,out.stat().st_size,'bytes; 24 bars, 72 BPM, 60 seconds, six exact canon voices',roots)
