// Keep original offsets to highlight the exact matched tokens.
globalThis.analyze=function(text,sources,code=false){
 const tokens=s=>Array.from(s.matchAll(/[\p{L}\p{M}\p{N}_]+/gu),m=>({word:m[0].toLowerCase(),start:m.index,end:m.index+m[0].length}))
 const words=tokens(text), covered=new Set(), patterns=new Map(),hits=[]
 function grams(list,fn){
  for(let i=0;i<=list.length-5;i++)fn(list.slice(i,i+5).map(t=>t.word).join(' '),i)
 }
 grams(words,(key,i)=>{if(!patterns.has(key))patterns.set(key,[]);patterns.get(key).push(i)})
 for(const source of sources){
   const found=new Set(),seen=new Set()
   grams(tokens(source.text),key=>{if(seen.has(key))return;seen.add(key);for(const i of patterns.get(key)||[])for(let j=i;j<i+5;j++){found.add(j);covered.add(j)}})
   if(found.size)hits.push({name:source.name,count:found.size,indices:[...found]})
 }
 const lengths=text.split(/[.!?]+/).map(s=>tokens(s).length).filter(Boolean)
 const mean=words.length/lengths.length
 const variation=Math.sqrt(lengths.reduce((sum,n)=>sum+(n-mean)**2,0)/lengths.length)/mean
 return {words,covered,hits:hits.sort((a,b)=>b.count-a.count),score:words.length<5?null:Math.round(100*covered.size/words.length),style:code||lengths.length<5?null:Math.round(100*variation),lengths}
}
