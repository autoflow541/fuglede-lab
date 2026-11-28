"""Exact rational branch-and-bound certificates for the integer relaxation.

The LP solver proposes branch points and nonnegative Farkas multipliers.
The verifier uses only integer/Fraction arithmetic, checks both exhaustive
branches, and independently reconstructs every constraint. Timeouts are unknown.
"""
from __future__ import annotations
import argparse, json, math, time
from pathlib import Path
from fractions import Fraction as Q
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix
from coupled_sieve import model,exact_valid
from screen import totient
from delsarte_sieve import ramanujan
from analytic_sieve import reasons


def initial(n,m,case=None):
    ds,a,b,hi=model(n,m);k=len(hi);a=[list(row) for row in a];b=list(b);base=len(a)
    for j,h in enumerate(hi):
        row=[0]*k;row[j]=1;a.append(row);b.append(h)
    if case is not None and case.startswith(('direct_support:','quotient_support:','bounded_direct_support:','bounded_quotient_support:','primitive_direct_support:','primitive_quotient_support:','bounded_bad_signature:','primitive_bad_signature:','ranked_bad_signature:','conditioned_bad_signature:','ranked_direct_support:','ranked_unbalanced_5:','ranked_balanced_support:','rankone_direct_support:','rankone_unbalanced_5:','rankone_balanced_support:')):
        mode,raw_h,raw_z=case.split(':');conditioned=mode.startswith('conditioned_');rankone=mode.startswith('rankone_');ranked=mode.startswith('ranked_') or conditioned or rankone;primitive=mode.startswith('primitive_') or ranked;bounded=mode.startswith('bounded_') or primitive;mode=mode.removeprefix('bounded_').removeprefix('primitive_').removeprefix('ranked_').removeprefix('conditioned_').removeprefix('rankone_');h=int(raw_h);z=tuple(map(int,raw_z.split(',')))
        if h<2 or n%h or not z or z!=tuple(sorted(set(z))) or any(d<2 or h%d for d in z):raise ValueError('Invalid support')
        a[base-1]=[0]*k;b[base-1]=0
        if mode=='bad_signature':
            if h!=n:raise ValueError('Signature must use the full group')
            for d in ds:
                if d in z:continue
                # Missing zero order: E_d(A)>=phi(d) by the nonzero integral norm.
                # Row orthogonality then prohibits any spectrum difference of order d.
                row=[0]*k;row[3*len(ds)+ds.index(d)]=1;a.append(row);b.append(0)
                row=[0]*k
                for j,e in enumerate(ds):row[j]=-2*ramanujan(d,n//e)
                a.append(row);b.append((m-1)*totient(d))
        elif mode=='unbalanced_5':
            if n!=360 or h!=n or z!=(5,) or m%5:raise ValueError('Invalid balance case')
            row=[0]*k
            for j,d in enumerate(ds):row[j]=-2*ramanujan(5,n//d)
            a.append(row);b.append(4*m-10)
        else:
            if mode=='balanced_support':
                if n!=360 or h!=72 or m%5:raise ValueError('Invalid balanced support')
                for side in (0,1):
                    row=[0]*k
                    for j,d in enumerate(ds):row[side*len(ds)+j]=2*ramanujan(5,n//d)
                    a.append(row);b.append(-4*m)
            for d in z:
                row=[0]*k
                for e in ds:
                    if (mode in ('direct_support','balanced_support') and e==d) or (mode=='quotient_support' and e//math.gcd(e,n//h)==d):row[2*len(ds)+ds.index(e)]=-1
                a.append(row);b.append(-1)
        if bounded:
            from screen import factors
            from nondivisor_search import vp
            for d in ds:
                capacity=min([m,d]+[d//p**max(0,vp(d,p)-vp(m,p)) for p in factors(d)])
                q,r=divmod(m,capacity);upper=q*capacity*(capacity-1)//2+r*(r-1)//2
                if upper>=m*(m-1)//2:continue
                for s in (0,1):
                    row=[0]*k
                    for j,e in enumerate(ds):
                        if d%e==0:row[s*len(ds)+j]=1
                    a.append(row);b.append(upper)
            # Galois block-rank divisibility: for r+t<=v_p(N),
            # m divides every product of the two residue-layer sizes.
            def min_pairs(q,step):
                units=m//step;u,v=divmod(units,q)
                return (q-v)*(step*u)*(step*u-1)//2+v*(step*(u+1))*(step*(u+1)-1)//2
            if primitive:
                for p in factors(n):
                    for s in (0,1):
                        row=[0]*k
                        for j,d in enumerate(ds):
                            if vp(d,p)==vp(n,p):row[(2+s)*len(ds)+j]=-1
                        a.append(row);b.append(-1)
            md=[d for d in range(1,m+1) if m%d==0 and (not primitive or 1<d<m)]
            for p in factors(n):
                for r in range(1,vp(n,p)):
                    for t in range(1,vp(n,p)-r+1):
                        if primitive and not md:
                            a.append([0]*k);b.append(-1);continue
                        pairs=[(min_pairs(p**r,d),min_pairs(p**t,m//d)) for d in md]
                        if primitive:
                            weights=tuple((u,v) for u in range(-3,4) for v in range(-3,4) if (u or v) and math.gcd(abs(u),abs(v))==1)
                            def upper(step):return (m-step)*(m-step-1)//2+step*(step-1)//2
                        else:weights=((1,1),(1,2),(2,1),(1,3),(3,1),(1,4),(4,1))
                        for u,v in weights:
                            if primitive:
                                low=min(u*(min_pairs(p**r,d) if u>=0 else upper(d))+v*(min_pairs(p**t,m//d) if v>=0 else upper(m//d)) for d in md)
                            else:
                                low=min(u*x+v*y for x,y in pairs)
                                if low<=u*min_pairs(p**r,1)+v*min_pairs(p**t,1):continue
                            row=[0]*k
                            for j,d in enumerate(ds):
                                if (n//p**r)%d==0:row[j]=-u
                                if (n//p**t)%d==0:row[len(ds)+j]=-v
                            a.append(row);b.append(-low)
        if ranked:
            if n!=360 or m not in (10,15,20,30,60):raise ValueError('Rank profiles only configured for N360')
            from rank_profiles import inequalities,conditioned_inequalities
            for p,e,w,low in (conditioned_inequalities(m,z) if conditioned else inequalities(m)):
                row=[0]*k
                for s in (0,1):
                    for r in range(1,e):
                        for j,d in enumerate(ds):
                            if (n//p**r)%d==0:row[s*len(ds)+j]-=w[s*(e-1)+r-1]
                a.append(row);b.append(-low)
        if rankone:
            if (n,m)!=(360,30):raise ValueError('Rank-one model is configured for N360,m30')
            from rankone_bounds import inequalities as rankone_inequalities
            for side,w,low in rankone_inequalities():
                rr=[0]*k
                for s,r,coef in ((0,2,w[0]),(0,4,w[1]),(1,2,w[2]),(1,4,w[3]),(side,6,w[4]),(side,10,w[4])):
                    for j,d in enumerate(ds):
                        if (n//r)%d==0:rr[s*len(ds)+j]-=coef
                a.append(rr);b.append(-low)
    elif case is not None:
        bad=case.startswith('bad_layer_support:')
        projected=case.startswith('projected_bad_support:')
        if n!=180 or (case=='unbalanced_5' and m not in (5,10,15,30)) or (case=='mixed_primary_layers' and m not in (10,15)) or (bad and m not in (10,15,30)) or (projected and m not in (2,3,4,6,9,12,18)) or (not bad and not projected and case not in ('unbalanced_5','mixed_primary_layers')):
            raise ValueError('Unrecognized proof case')
        a[base-1]=[0]*k;b[base-1]=0
        if case=='unbalanced_5':
            r=[0]*k
            for j,d in enumerate(ds):r[j]=-2*ramanujan(5,n//d)
            a.append(r);b.append(4*m-10)
        elif projected:
            z=tuple(map(int,case.split(':',1)[1].split(',')))
            if not z or z!=tuple(sorted(set(z))) or any(d<2 or 36%d for d in z):raise ValueError('Invalid projected support')
            h=len(ds)
            for d in z:
                r=[0]*k;r[2*h+ds.index(d)]=-1;r[2*h+ds.index(5*d)]=-1;a.append(r);b.append(-1)
        else:
            # Use the independently established layer balance for both sets.
            h=len(ds)
            for s in (0,1):
                r=[0]*k
                for j,d in enumerate(ds):r[s*h+j]=2*ramanujan(5,n//d)
                a.append(r);b.append(-4*m)
            if bad:
                z=tuple(map(int,case.split(':',1)[1].split(',')))
                if not z or z!=tuple(sorted(set(z))) or any(d<2 or 36%d for d in z):raise ValueError('Invalid bad support')
                for d in z:
                    # A positive difference forces its binary indicator to one.
                    r=[0]*k;r[2*h+ds.index(d)]=-1;a.append(r);b.append(-1)
            else:
                p=m//5
                # Same-five-layer pairs with primary orders p AND p^2.
                for j in (1,2):
                    r=[0]*k
                    for i,d in enumerate(ds):
                        if 36%d==0 and d%(p**j)==0 and d%(p**(j+1))!=0:r[i]=-1
                    a.append(r);b.append(-1)
    return ds,a,b,hi,base


def verify_leaf(a,b,weights):
    try:
        y=[(int(i),Q(v)) for i,v in weights]
        if len({i for i,v in y})!=len(y) or any(i<0 or i>=len(b) or v<=0 for i,v in y):return False
        return sum(b[i]*v for i,v in y)<0 and all(sum(a[i][j]*v for i,v in y)>=0 for j in range(len(a[0])))
    except (ValueError,TypeError,ZeroDivisionError,IndexError):return False


def farkas(a,b,base,k):
    # A^T y>=0, y>=0, sum y=1. Minimize b^T y.
    arr=np.asarray(a,dtype=float)
    def recover(r,scales):
        if not r.success or r.fun>=-1e-14:return None
        for den in (10**5,10**8,10**12):
            y=[max(Q(0),Q(float(v)).limit_denominator(den))/int(s) for v,s in zip(r.x,scales)]
            for j in range(k):
                deficit=-sum(y[i]*a[i][j] for i in range(len(y)) if y[i] and a[i][j])
                if deficit>0:y[base+j]+=deficit
            weights=[[i,str(v)] for i,v in enumerate(y) if v]
            if verify_leaf(a,b,weights):return weights
        return None
    opts={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9}
    r=linprog(b,A_ub=-arr.T,b_ub=np.zeros(k),A_eq=np.ones((1,len(b))),b_eq=[1],bounds=(0,None),method='highs',options=opts)
    cert=recover(r,[1]*len(b))
    if cert is not None:return cert
    # Numerically difficult leaves: normalize integer rows and reconstruct in
    # original coordinates. Every candidate is still checked exactly.
    scales=[max(1,abs(v),max(map(abs,row))) for row,v in zip(a,b)]
    scaled=arr/np.asarray(scales)[:,None];rhs=np.asarray(b,dtype=float)/scales
    for method in ('highs-ds','highs-ipm'):
        r=linprog(rhs,A_ub=-scaled.T,b_ub=np.zeros(k),A_eq=np.ones((1,len(b))),b_eq=[1],bounds=(0,None),method=method,options=opts)
        cert=recover(r,scales)
        if cert is not None:return cert
    return None


def branch_row(k,j,cut,upper):
    a=[0]*k;a[j]=1 if upper else -1
    return a,cut if upper else -cut-1


def prove(n,m,node_limit=10000,seconds=30,case=None,profile_branch=False):
    ds,root_a,root_b,hi,base=initial(n,m,case);k=len(hi);h=len(ds);start=time.monotonic();nodes=0;leaves=0;unknown_reason=None
    profile_forms=[]
    if profile_branch:
        if n!=360 or not case or not case.startswith(('ranked_bad_signature:','conditioned_bad_signature:','ranked_direct_support:','ranked_unbalanced_5:','ranked_balanced_support:','rankone_direct_support:','rankone_unbalanced_5:','rankone_balanced_support:')):raise ValueError('Profile branching requires ranked N360 case')
        from rank_profiles import joint_points,conditioned_points
        for p,e in ((2,3),(3,2)):
            pts=conditioned_points(m,p,e,tuple(map(int,case.split(':')[2].split(',')))) if case.startswith('conditioned_') else joint_points(m,p,e,True)
            for side in (0,1):
                for depth in range(1,e):
                    values=sorted({q[side*(e-1)+depth-1] for q in pts})
                    row=[int(side*h<=j<(side+1)*h and (n//p**depth)%ds[j%h]==0) for j in range(k)]
                    profile_forms.append((p,side,depth,row,values))
    def rec(a,b):
        nonlocal nodes,leaves,unknown_reason
        if nodes>=node_limit or time.monotonic()-start>=seconds:unknown_reason="budget";return None
        nodes+=1
        r=linprog(np.zeros(k),A_ub=csr_matrix(a),b_ub=b,bounds=(0,None),method='highs',options={'time_limit':max(.01,seconds-(time.monotonic()-start)),'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
        if r.status in (2,4):
            cert=farkas(a,b,base,k)
            if cert is not None:
                leaves+=1;return {'farkas':cert}
            # A numerical LP failure is not an exclusion. Retry the identical
            # system with positive row scaling and another LP algorithm.
            scales=np.asarray([max(1,abs(v),max(map(abs,row))) for row,v in zip(a,b)],dtype=float)
            scaled=csr_matrix(np.asarray(a,dtype=float)/scales[:,None]);rhs=np.asarray(b,dtype=float)/scales
            for method in ('highs-ds','highs-ipm'):
                if time.monotonic()-start>=seconds:break
                rr=linprog(np.zeros(k),A_ub=scaled,b_ub=rhs,bounds=(0,None),method=method,options={'time_limit':max(.01,seconds-(time.monotonic()-start)),'primal_feasibility_tolerance':1e-8,'dual_feasibility_tolerance':1e-8})
                if rr.success:r=rr;break
            if not r.success:unknown_reason="farkas_reconstruction_or_numerical_LP_failure";return None
        if not r.success:unknown_reason=f"LP_status_{r.status}: {r.message}";return None
        x=r.x
        # Exact disjunction: a real spectral pair's within-layer count belongs
        # to the finite projection of compatible integer occupancy profiles.
        gaps=[]
        for p,side,depth,row,values in profile_forms:
            v=sum(c*t for c,t in zip(row,x))
            from bisect import bisect_left
            i=bisect_left(values,v)
            if i and i<len(values) and values[i-1]+1e-6<v<values[i]-1e-6:
                lo,hi_gap=values[i-1],values[i]
                gaps.append((min(v-lo,hi_gap-v)/(len(values)**.5),p,side,depth,lo,hi_gap,row))
        if gaps:
            _,p,side,depth,lo,hi_gap,row=max(gaps)
            left=rec(a+[row],b+[lo])
            if left is None or 'feasible' in left:return left
            right=rec(a+[[-u for u in row]],b+[-hi_gap])
            if right is None or 'feasible' in right:return right
            return {'layer_split':[p,side,depth,lo,hi_gap],'le':left,'gt':right}
        # Branch on the positive-difference indicator of the largest conflicting
        # Fourier energy first, rather than branching arbitrarily on counts.
        choices=[]
        for s in range(2):
            for i,d in enumerate(ds):
                j=(2+s)*h+i
                if 1e-7<x[j]<1-1e-7:
                    E=m*totient(d)+sum(2*x[(1-s)*h+t]*ramanujan(d,n//e) for t,e in enumerate(ds))
                    score=x[s*h+i]*max(E,0)/(m*m*totient(d))
                    choices.append((score,j,0))
        if choices:_,j,cut=max(choices)
        else:
            frac=[(min(v-math.floor(v),math.ceil(v)-v),j,math.floor(v)) for j,v in enumerate(x) if abs(v-round(v))>1e-7]
            if not frac:
                ints=[int(round(v)) for v in x]
                if exact_valid(a,b,hi,ints):return {'feasible':ints}
                unknown_reason='invalid_rounded_LP_solution';return None
            _,j,cut=max(frac)
        l,bl=branch_row(k,j,cut,True);r,br=branch_row(k,j,cut,False)
        left=rec(a+[l],b+[bl])
        if left is None or 'feasible' in left:return left
        right=rec(a+[r],b+[br])
        if right is None or 'feasible' in right:return right
        return {'j':j,'cut':cut,'le':left,'gt':right}
    tree=rec(root_a,root_b);out={'n':n,'m':m,'nodes':nodes,'leaves':leaves,'seconds':round(time.monotonic()-start,3)}
    if case is not None:out['case']=case
    if tree is None:out.update(state='unknown',unknown_reason=unknown_reason)
    elif 'feasible' in tree:out.update(state='relaxation_feasible',histogram=tree['feasible'])
    else:
        out.update(state='certified_infeasible',proof=tree)
        assert verify(out)
    return out


def verify(report):
    try:
        n,m=report['n'],report['m'];ds,a,b,hi,base=initial(n,m,report.get('case'));k=len(hi)
        def rec(node,a,b):
            if 'farkas' in node:return verify_leaf(a,b,node['farkas'])
            if 'layer_split' in node:
                from verify_coupled_certificates import layer_split_rows
                l,bl,r,br=layer_split_rows(n,m,report.get('case'),node['layer_split'])
                return rec(node['le'],a+[l],b+[bl]) and rec(node['gt'],a+[r],b+[br])
            j,cut=node['j'],node['cut']
            if type(j)!=int or type(cut)!=int or not 0<=j<k:return False
            l,bl=branch_row(k,j,cut,True);r,br=branch_row(k,j,cut,False)
            return rec(node['le'],a+[l],b+[bl]) and rec(node['gt'],a+[r],b+[br])
        return report['state']=='certified_infeasible' and rec(report['proof'],a,b)
    except (KeyError,TypeError,ValueError,IndexError,RecursionError):return False


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--orders',nargs='+',type=int,default=[60,120]);p.add_argument('--size',type=int);p.add_argument('--seconds',type=float,default=15);p.add_argument('--nodes',type=int,default=10000);p.add_argument('--output',type=Path,default=Path('coupled-proofs.json'));p.add_argument('--verify',type=Path);args=p.parse_args()
    if args.verify:
        rr=json.loads(args.verify.read_text());rr=rr if isinstance(rr,list) else [rr];cert=[r for r in rr if r['state']=='certified_infeasible'];assert all(verify(r) for r in cert);print('Verified',len(cert),'exact exclusion certificates');raise SystemExit
    res=[]
    for n in args.orders:
        for m in ([args.size] if args.size else range(2,n)):
            if n%m and not reasons(n,m):
                r=prove(n,m,args.nodes,args.seconds);res.append(r);print({k:v for k,v in r.items() if k not in ('proof','histogram')},flush=True)
                args.output.write_text(json.dumps(res,separators=(',',':'))+'\n')
