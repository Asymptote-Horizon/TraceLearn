import '../public/engine.js'
import test from 'node:test'
import assert from 'node:assert/strict'
const ref={name:'x',text:'One two three four five six'}
test('union coverage, punctuation and case',()=>{const r=analyze('one, TWO three four five six seven eight',[ref,ref]);assert.equal(r.score,75);assert.equal(r.hits.length,2)})
test('abstain on short input',()=>assert.equal(analyze('a b',[]).score,null))
test('ignore prose style in code',()=>assert.equal(analyze('a.b.c.d.e.',[],true).style,null))
test('no match',()=>assert.equal(analyze('a b c d e',[ref]).score,0))
