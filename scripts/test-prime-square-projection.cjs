/* Exact projected and cross-phase Gram tests; not a proof. */
const assert=require('node:assert/strict');
const {exactZeros,clique}=require('../src/engine.cjs');
function inv(a,n){if(n===1)return 0;for(let x=1;x<n;x++)if(a*x%n===1)return x;throw Error('No inverse')}
function* combos(n,m,prefix=[0],lo=1){if(prefix.length===m){yield prefix;return}for(let i=lo;i<=n-(m-prefix.length);i++)yield* combos(n,m,[...prefix,i],i+1)}
function mod(x,n){return ((x%n)+n)%n}
function check(h,p,A,L){const k=h*p*p,ip=inv(p*p,h),ih=inv(h,p*p),rows=A.map(x=>[x%h,x%p,Math.floor(x%(p*p)/p)]),cols=L.map(x=>{const y=x*ih%(p*p);return [x*ip%h,y%p,Math.floor(y/p)]});assert.equal(new Set(rows.map(r=>r[0])).size,A.length);assert.equal(new Set(cols.map(r=>r[0])).size,L.length);for(let s=0;s<A.length;s++)for(let t=0;t<s;t++)for(let u=0;u<p;u++)for(let v=0;v<p;v++){
 const [x,i,a]=rows[s],[xx,ii,aa]=rows[t];const ord=h*p;const exps=cols.map(([y,j,b])=>mod(p*(x-xx)*y+h*(u*(i-ii)*b+v*(a-aa)*j),ord));assert(exactZeros(ord,exps).orders.includes(ord));
}}
let count=0;
for(const [h,p] of [[2,3],[4,3],[2,5]]){let n=h*p*p;for(const m of [2,4]){if(m>h)continue;for(const A of combos(n,m)){const z=exactZeros(n,A);const r=clique(n,new Set(z.zeros),m,100000);if(r.state==='yes'){check(h,p,A,r.witness);count++}else assert.notEqual(r.state,'unknown')}}console.log(`checked n=${n}, cumulative ${count}`)}
console.log('Exact Galois phase families and projected pairs:',count);
