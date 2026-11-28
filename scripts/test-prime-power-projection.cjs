/* Exact tests of the independent base-p phase family, for odd p^e. */
const assert=require('node:assert/strict');
const {exactZeros,clique}=require('../src/engine.cjs');
const mod=(x,n)=>((x%n)+n)%n;
function inv(a,n){if(n===1)return 0;for(let i=1;i<n;i++)if(a*i%n===1)return i;throw Error('inverse')}
function digits(x,p,e){return Array.from({length:e},(_,i)=>Math.floor(x/p**i)%p)}
function crt(x,a,h,P){return mod(x+h*mod((a-x)*inv(h,P),P),h*P)}
function *tuples(p,e){for(let n=0;n<p**e;n++)yield digits(n,p,e)}
function check(h,p,e,A,L){const P=p**e,N=h*P,m=A.length;const z=exactZeros(N,A);assert(L.every(x=>L.every(y=>x===y||z.zeros.includes(mod(x-y,N)))));
 const ip=inv(P,h),ih=inv(h,P);const rows=A.map(x=>[x%h,digits(x%P,p,e)]),cols=L.map(x=>[mod(x*ip,h),digits(mod(x*ih,P),p,e)]);assert.equal(new Set(rows.map(r=>r[0])).size,m);assert.equal(new Set(cols.map(r=>r[0])).size,m);
 // All coefficient vectors, including all-zero and partial elimination.
 const ord=h*p;for(let i=0;i<m;i++)for(let j=0;j<i;j++)for(const t of tuples(p,e)){
  const [x,a]=rows[i],[xx,aa]=rows[j];const values=cols.map(([y,b])=>mod(p*(x-xx)*y+h*t.reduce((acc,u,k)=>acc+u*(a[k]-aa[k])*b[e-1-k],0),ord));
  assert(exactZeros(ord,values).orders.includes(ord),JSON.stringify({h,p,e,A,L,i,j,t}));
 }
}
let rnd=20261127;function rng(n){rnd=(Math.imul(rnd,1664525)+1013904223)>>>0;return rnd%n}
let count=0;
for(const [h,p,e] of [[2,3,1],[4,3,2],[4,3,3],[2,3,4],[2,3,5],[2,5,3],[3,5,3],[4,7,2]]){
 const P=p**e,N=h*P;for(let t=0;t<24;t++){
  // Known full factor pair, with independent upper-digit lifts. One side
  // can have arbitrary p-coordinate, the other a constant, or both have
  // differences in complementary p-adic ideals so phases are separable.
  const r=rng(e+1),s=e-r,a0=rng(P),b0=rng(P);
  const A=Array.from({length:h},(_,x)=>crt(x,mod(a0+p**r*rng(p**(e-r)),P),h,P));
  const L=Array.from({length:h},(_,y)=>crt(mod(y*P,h),mod(h*(b0+p**s*rng(p**(e-s))),P),h,P));
  check(h,p,e,A,L);count++;
 }
 // Unstructured search for small exact pairs, in addition to constructions.
 for(let t=0;t<40;t++){
  const m=h===2?2:Math.min(3,h);if(m%p===0)continue;let a=new Set([0]);while(a.size<m)a.add(rng(N));const A=[...a];const z=exactZeros(N,A);const l=clique(N,new Set(z.zeros),m,100000);if(l.state==='yes'){check(h,p,e,A,l.witness);count++}
 }
 console.log(`N=${N}, p^e=${P}, total ${count} exact pairs`);
}
console.log('PASS',count,'spectral pairs, including independent digit-phase vectors and all-zero projection.');
