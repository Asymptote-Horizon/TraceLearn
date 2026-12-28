import assert from 'node:assert/strict'
import fs from 'node:fs'
import vm from 'node:vm'
import test from 'node:test'
test('faculty and student review cycle',async()=>{
const mem={},events={},root={addEventListener:(k,v)=>events[k]=v}
const ctx={window:null,localStorage:{getItem:k=>mem[k],setItem:(k,v)=>mem[k]=v},scrollTo(){},FormData:class{constructor(f){this.f=f}get(k){return this.f[k]}}}
ctx.window=ctx
for(const path of ['public/engine.js','public/icons.js','workspace.js'])vm.runInNewContext(fs.readFileSync(path,'utf8').replace('export function mount','function mount'),ctx)
ctx.mount(root)
function click(a){assert.ok(root.innerHTML.includes('data-a="'+a+'"'),a);events.click({target:{closest:()=>({dataset:{a}})}})}
async function submit(id,decision){assert.ok(root.innerHTML.includes('id="'+id+'"'));await events.submit({preventDefault(){},target:{id,note:'A reason',decision}})}
click('enter');click('open:1');click('highlight:0');assert.match(root.innerHTML,/<mark>/)
click('tab:Understanding');await submit('ask')
click('switch');click('enter');assert.ok(!root.innerHTML.includes('Kabir'));click('open:1');click('tab:Understanding');await submit('answer')
click('switch');click('enter');click('open:1');click('tab:Review history');await submit('decide','Revision requested')
click('switch');click('enter');click('open:1');click('tab:Review history');await submit('challenge')
click('switch');click('enter');click('appeal');click('open:1');click('tab:Review history');await submit('decide','Accepted')
assert.equal(JSON.parse(mem['folio-v1']).rows[0].status,'Accepted')
click('refs');click('add')
})
