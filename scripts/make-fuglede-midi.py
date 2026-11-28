"""Original B-minor canon from an exact RTX 4060 Ti Vuza tiling witness.
Standard MIDI file format 1; no external Python dependencies.
"""
import json,struct,sys,math
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
W=json.loads((ROOT/'research/rtx4060ti-vuza-10000-2026-11-25.json').read_text())['sample_canons'][0]
N=720;A=sorted(W['motif']);B=sorted(W['entries']);L=sorted(W['spectrum'])
assert len(A)==len(L)==30 and len(B)==24
assert Counter((a+b)%N for a in A for b in B)==Counter(range(N))
assert all(N//math.gcd(N,x-y) in W['zero_orders'] for x in L for y in L if x!=y)
PPQ=480;STEP=PPQ//4;END=N*STEP;BPM=90
SCALE=(0,2,3,5,7,8,10)

def vlq(n):
    out=[n&127];n>>=7
    while n:out.append(128|(n&127));n>>=7
    return bytes(reversed(out))
def meta(t,p):return bytes((0xff,t))+vlq(len(p))+p
def track(name,events):
    events=[(0,-1,meta(3,name.encode('utf8'))),*events,(END,99,meta(0x2f,b''))];last=0;data=bytearray()
    for tick,priority,payload in sorted(events,key=lambda e:(e[0],e[1])):
        assert 0<=tick<=END;data+=vlq(tick-last)+payload;last=tick
    return b'MTrk'+struct.pack('>I',len(data))+data

def note(events,ch,pitch,tick,dur,velocity):
    assert 0<=pitch<128 and tick+dur<=END
    events.extend([(tick,2,bytes((0x90|ch,pitch,velocity))),(tick+dur,1,bytes((0x80|ch,pitch,0)))])

def pitch_for(i,j,lane,step):
    # Spectrum residues supply the scale degrees; entry index supplies an
    # alternate cyclic permutation. Downbeats emphasize the B tonic/fifth.
    degree=(L[(i+3*j)%len(L)]%7)
    if step%20==0:degree=0
    if lane==0:return 35+SCALE[degree]
    if lane==1:return 47+SCALE[degree]
    return 59+SCALE[degree]+(12 if L[(i+j)%len(L)]%5==0 else 0)

# Assign each canon entry to one of four instrumental lanes. The union of
# all rhythmic onsets is exactly one onset at each of the 720 grid slots.
lanes=[[] for _ in range(4)]
for j,b in enumerate(B):
    lane=j%4
    for i,a in enumerate(A):
        t=(a+b)%N;lanes[lane].append((t,i,j))
assert sorted(t for lane in lanes for t,i,j in lane)==list(range(N))
conductor=[(0,0,meta(0x51,round(60_000_000/BPM).to_bytes(3,'big'))),(0,0,meta(0x58,bytes([5,2,24,8]))),(0,0,meta(0x59,bytes([2,1]))), (0,0,meta(1,b'720-step aperiodic spectral tiling; all attacks cover the grid exactly once; pitch mapping is artistic.'))]
for bar in (0,9,18,27):conductor.append((bar*20*STEP,0,meta(6,f'Cycle section {bar//9+1}'.encode())))
tracks=[track('FUGLEDE | 720-step canon | B minor',conductor)]
for lane,(ch,program,name) in enumerate([(0,33,'B minor - bass'),(1,30,'B minor - distortion guitar'),(2,81,'Spectrum - synth lead'),(9,None,'Percussion - canon hits')]):
    ev=[]
    if program is not None:ev.append((0,0,bytes([0xc0|ch,program])))
    ev.append((0,0,bytes([0xb0|ch,7,100 if lane!=2 else 82])))
    seq=sorted(lanes[lane]);
    for k,(t,i,j) in enumerate(seq):
        next_t=seq[k+1][0] if k+1<len(seq) else N
        gap=next_t-t; tick=t*STEP; strong=t%20==0; beat=t%4==0
        v=(100 if strong else 89 if beat else 73)+(L[i]%9)-4
        if lane==3:
            drum=36 if strong or t%20 in (0,8,12) else 38 if t%20 in (4,16) else (45,42,46,41,49)[L[i]%5]
            note(ev,ch,drum,tick,min(60,END-tick),min(v+8,127));continue
        n=pitch_for(i,j,lane,t);dur=min(gap*STEP-5, (STEP*3 if lane in (0,1) and beat else STEP*2 if lane==2 else STEP-5),END-tick)
        note(ev,ch,n,tick,max(1,dur),v)
        if lane==1:note(ev,ch,n+7,tick,max(1,dur),max(45,v-9))
    tracks.append(track(name,ev))
path=Path(sys.argv[1] if len(sys.argv)>1 else 'Fuglede_720_B_Minor_Canon.mid');path.parent.mkdir(parents=True,exist_ok=True)
path.write_bytes(b'MThd'+struct.pack('>IHHH',6,1,len(tracks),PPQ)+b''.join(tracks))
print(path, path.stat().st_size,'bytes; 720 exact onset locations; 36 bars of 5/4; 90 BPM; 2:00')
