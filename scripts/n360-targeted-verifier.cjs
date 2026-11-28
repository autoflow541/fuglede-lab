/* Independent exact cyclotomic audit and bitset clique decisions. */
const readline=require('node:readline');
const {exactZeros,exactCover}=require('../src/engine.cjs');
function diffMask(n,a){let mask=0n;for(const x of a)for(const y of a)if(x!==y)mask|=1n<<BigInt((x-y+n)%n);return mask}
function clique(n,base,target,budget){
  const full=(1n<<BigInt(n))-1n,bits=Array.from({length:n},(_,i)=>1n<<BigInt(i)),idx=new Map(bits.map((b,i)=>[b,i]));
  const adj=bits.map((b,i)=>((base<<BigInt(i))|(base>>BigInt(n-i)))&full);
  let nodes=0,limited=false;
  function search(path,remaining){
    if(path.length===target)return path;
    if(++nodes>budget){limited=true;return null}
    let order=[],bound=[],uncolored=remaining,color=0;
    while(uncolored){color++;let independent=uncolored;while(independent){const bit=independent&-independent,v=idx.get(bit);order.push(v);bound.push(color);uncolored&=~bit;independent&=~(bit|adj[v]);}}
    for(let i=order.length-1;i>=0;i--){if(path.length+bound[i]<target)return null;const v=order[i],bit=bits[v];const hit=search([...path,v],remaining&adj[v]);if(hit||limited)return hit;remaining&=~bit;}
    return null;
  }
  const w=search([0],base);
  if(w&&w.some(x=>w.some(y=>x!==y&&!(base&(1n<<BigInt((x-y+n)%n))))))throw Error('Invalid clique witness');
  return {state:w?'yes':limited?'unknown':'no',nodes,witness:w||null};
}
function audit(n,a,orders,diff){const z=exactZeros(n,a);if(JSON.stringify(z.orders)!==JSON.stringify(orders))throw Error('Cyclotomic signature mismatch');if(diffMask(n,a)!==BigInt('0x'+diff))throw Error('Difference mask mismatch');return z}
function verify(n,x,budget){
 const a=x.a,z=audit(n,a,x.orders,x.diff),m=a.length;
 if(x.kind==='audit')return {state:'yes'};
 if(x.kind==='spectral'){let mask=z.zeros.reduce((s,t)=>s|(1n<<BigInt(t)),0n);return clique(n,mask,m,budget)}
 if(x.kind==='tiling'){if(n%m)return {state:'no',nodes:0,witness:null};const allowed=((1n<<BigInt(n))-2n)&~diffMask(n,a);let r=clique(n,allowed,n/m,budget);if(r.state==='no'){const t=exactCover(n,a,budget);if(t.state==='yes')throw Error('Independent exact cover contradicts clique no');r.exact_cover=t.state}return r}
 throw Error('Unknown kind');
}
const rl=readline.createInterface({input:process.stdin,crlfDelay:Infinity});
rl.on('line',line=>{try{const {n,jobs,budget}=JSON.parse(line);console.log(JSON.stringify({results:jobs.map(x=>verify(n,x,budget))}))}catch(e){console.log(JSON.stringify({error:String(e)}))}});
