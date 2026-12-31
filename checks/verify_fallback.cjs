// Offline only. Run just the pinned routing expressions with synthetic inputs.
// The global aliases, resource observer, clock, flag and metrics sink are test doubles.
const fs = require('node:fs'), path = require('node:path'), vm = require('node:vm')
const assert = require('node:assert/strict'), crypto = require('node:crypto')
function read(name, digest) {
  const buf = fs.readFileSync(path.join(__dirname, '..', 'raw', 'routing', name))
  assert.equal(crypto.createHash('sha256').update(buf).digest('hex'), digest)
  return buf.toString()
}
const src = read('shared-l-p-m-w-14-BmVUI1p1.js','13190f4f525b53c6d45e5ba65e8a27726f83b4556be6012b9bb9ca1e05bf6d99')
const sdk = read('vendor-datadog-CI64af58.js','29d88746d2d11e75902a14fed2d5f3fc8177d37f4940859efff150cd2a090cde')
for (const s of ['_dd.retry_after=${i.lastFailureStatus}','lastFailureStatus:n.status','vn=(function(e){return e>=500})','e.status===408||e.status===429||vn(e.status)']) assert(sdk.includes(s))
function part(start, end, skip=0) {
  const i=src.indexOf(start), j=src.indexOf(end,i)
  assert(i>=0 && j>i && j-i<700)
  return src.slice(i+skip,j)
}
const timer=part('function mU(e,a)','function tp(')
const listen=part('ftS=(function(){var n=',',MD=',4)
const proxy=part('proxy:(r=>{var e=TK','}),r(),yX()',6)
const host='https://browser-intake-us5-datadoghq.com/api/v2/rum?'
const origin='https://example.test', key='dd-request-id=test', resource=origin+'/api/v2/rum?'+key
function tab() {
  let now=100, observer, markers=[]
  const env={performance:{now:()=>now}, rn:{origin}, FC:fn=>observer=fn, TK:()=>true, TY:()=>({}),
    zt:Number, Cy:Math.min, Lf:x=>x, ie:1, setTimeout:fn=>fn(), RZ:(_,e)=>markers.push([e.attributes.trigger,e.attributes.status])}
  const route=vm.runInNewContext('var Qi=0,ai=0;'+timer+';'+listen+'();'+proxy,env,{timeout:200})
  return {markers, advance:ms=>now+=ms, status:(responseStatus,name=resource)=>observer([{name,responseStatus}]),
    direct:(count=0,code=503)=>route({path:'/api/v2/rum',parameters:key+(count?'&_dd.retry_count='+count+'&_dd.retry_after='+code:'')}).startsWith(host)}
}
for (let s=399;s<=500;s++) {
  const t=tab()
  t.status(s)
  assert.equal(t.direct(),s>400 && s<500 && ![408,413,429].includes(s))
}
for(const url of [resource+'&for=boot-crash',origin+'/api/v2/rum?x=1',resource.replace('example.test','other.test')]) {
  const t=tab()
  t.status(403,url)
  assert(!t.direct())
}
const a=tab()
a.status(403)
assert(a.direct())
a.advance(899999)
assert(a.direct())
a.advance(1)
assert(!a.direct())
assert.deepEqual(a.markers,[['refused',403]])
const b=tab()
assert.deepEqual([0,1,2,3].map(i=>b.direct(i)),[false,false,false,true])
assert.deepEqual(b.markers,[['retries',503]])
const c=tab()
assert(!c.direct(3))
assert(!c.direct(4,0))
assert(!c.direct(5))
assert(!c.direct(6))
assert(c.direct(7))
console.log('Pinned expressions passed status, URL, timer and retry checks with simulated inputs.')
