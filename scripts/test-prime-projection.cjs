/* Exhaustive normalized spectral pairs by exact order-signature equivalence. */
const e=require('../src/engine.cjs');const gcd=(a,b)=>b?gcd(b,a%b):Math.abs(a);
function ds(n,a){let mask=0n;for(let j=0;j<a.length;j++)for(let k=0;k<j;k++)mask|=1n<<BigInt(n/gcd(n,a[j]-a[k]));return mask}
function zs(n,a){return e.exactZeros(n,a).orders.reduce((s,d)=>s|(1n<<BigInt(d)),0n)}
let total=0,pairs=0,fail=0,checks=[];
for(let N=3;N<=18;N++)for(let P=3;P<=N;P+=2){
 if(N%P||N%(P*P)===0||Array.from({length:Math.floor(Math.sqrt(P))-1},(_,i)=>i+2).some(q=>P%q===0))continue;
 let n=N/P,groups=new Map(),sets=0,pc=0;
 for(let b=0;b<(1<<(N-1));b++){
  let A=[0];for(let i=1;i<N;i++)if(b&(1<<(i-1)))A.push(i);
  if(A.length%P===0)continue;sets++;
  let z=zs(N,A),d=ds(N,A),B=[...new Set(A.map(x=>x%n))],inj=B.length===A.length;
  let zp=inj?zs(n,B):0n,dp=inj?ds(n,B):0n;
  let k=[z,d,inj,zp,dp].join(',');let g=groups.get(A.length)||new Map();groups.set(A.length,g);
  if(g.has(k))g.get(k).count++;else g.set(k,{z,d,inj,zp,dp,count:1});
 }
 for(let g of groups.values())for(let a of g.values())for(let l of g.values())if((l.d&a.z)===l.d){let count=a.count*l.count;pc+=count;if(!a.inj||!l.inj||(l.dp&a.zp)!==l.dp)fail+=count;}
 total+=sets;pairs+=pc;checks.push({N,P,sets,pairs:pc});
}
console.log(JSON.stringify({total,pairs,fail,checks},null,2));if(fail)process.exitCode=1;
