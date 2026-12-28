import {spawn} from 'node:child_process'
import {createInterface} from 'node:readline'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import vm from 'node:vm'
import test from 'node:test'

test('API client, workspace, FastAPI handlers and SQLite', {timeout:60000}, async t=>{
 const processApi=spawn('python',['-X','utf8','-u','-m','tests.bridge'],{stdio:['pipe','pipe','inherit']})
 t.after(()=>processApi.stdin.end())
 const lines=createInterface({input:processApi.stdout})[Symbol.asyncIterator]()
 async function fetch(path,{method,headers,body}){
   processApi.stdin.write(JSON.stringify({path,method,auth:headers.Authorization,data:body&&JSON.parse(body)})+'\n')
   const {value}=await lines.next()
   const {status,data}=JSON.parse(value)
   return {ok:status<400,status,json:async()=>data}
 }
 const events={},root={addEventListener:(k,v)=>events[k]=v}
 const ctx={window:null,fetch,AbortSignal,scrollTo(){},FormData:class{constructor(f){this.f=f}get(k){return this.f[k]}getAll(){return []}}}
 ctx.window=ctx
 for(const path of ['public/engine.js','public/icons.js','workspace.js','app/api-client.js'])
   vm.runInNewContext(fs.readFileSync(path,'utf8').replace('export function','function'),ctx)
 const request=ctx.createApi()
 ctx.mount(root,request)
 async function click(a){
   assert.ok(root.innerHTML.includes('data-a="'+a+'"'),a)
   await events.click({target:{closest:()=>({dataset:{a}})}})
 }
 async function submit(id,decision){
   assert.ok(root.innerHTML.includes('id="'+id+'"'))
   await events.submit({preventDefault(){},target:{id,note:'A reason',decision}})
 }
 await assert.rejects(request('workspace'),/expired/)
 await click('enter')
 await click('validation')
 assert.match(root.innerHTML,/20 of 20/)
 await click('home')
 await click('open:1')
 assert.match(root.innerHTML,/<mark>/)
 await click('tab:Understanding')
 await submit('ask')
 await click('switch')
 await click('enter')
 assert.ok(!root.innerHTML.includes('Kabir'))
 const db=await request('workspace')
 assert.equal(db.rows.length,4)
 assert.ok(db.rows.every(r=>r.owner==='Aarav Patil'))
 assert.equal(db.rows.find(r=>r.id===7).analysis.checks[0].gap,'11.5')
 assert.equal(db.refs.length,0)
 const act=(id,action)=>request('submissions/'+id+'/events','POST',{version:db.version,action,note:'test'})
 await assert.rejects(act(1,'Accepted'),/role/)
 await assert.rejects(act(2,'Response'),/unavailable/)
 await click('open:1')
 await click('tab:Understanding')
 await submit('answer')
 await assert.rejects(act(1,'Response'),/changed/)
 await click('switch')
 await click('enter')
 await click('open:1')
 await click('tab:Review history')
 await submit('decide','Revision requested')
 await click('switch')
 await click('enter')
 await click('open:1')
 await click('tab:Review history')
 await submit('challenge')
 await click('switch')
 await click('enter')
 await click('appeal')
 await click('open:1')
 await click('tab:Review history')
 await submit('decide','Accepted')
 const updated=await request('workspace')
 assert.equal(updated.rows[0].status,'Accepted')
 const item={title:'Report',text:'A new test case in Mumbai'}
 const batch=await request('submissions','POST',{version:updated.version,items:[item,item]})
 assert.equal(batch.rows[0].analysis.score,100)
 assert.equal(batch.created.length,2)
 const refs=await request('references','POST',{version:batch.version,items:[item]})
 assert.equal(refs.rows[0].analysis.hits.length,2)
 const duplicate={title:'Another',text:item.text}
 await assert.rejects(request('references','POST',{version:refs.version,items:[duplicate,duplicate]}),/unique/)
 assert.equal((await request('workspace')).refs.length,refs.refs.length)
 await click('add')
 const button={}
 await events.submit({preventDefault(){},target:{id:'upload',text:'This is a short paste.',title:'Sample report',isConnected:true,querySelector:()=>button}})
 assert.match(root.innerHTML,/Sample report/)
})
